"""Stage 1, discover (no AI, so it uses no Claude quota).

Finds new papers on arXiv (q-fin categories, newest first) and OpenAlex
(finance journals and SSRN-indexed working papers, metadata only, never
scraping SSRN), removes papers already seen or already in the library, applies a
cheap keyword filter, guesses whether free data could replicate the paper, and
appends the survivors to pipeline/queue/candidates.jsonl.

Older papers that look exactly copyable (:func:`is_copyable`) are found by :func:`search_archive`, which
texts.yml runs; every part of that archive is searched once.

Usage (from the repo root)::

    python -m pipeline discover               # daily: newest arXiv + recent OpenAlex works
    python -m pipeline discover --backfill    # once: most-cited OpenAlex works since 2010
    python -m pipeline discover --dry-run     # fetch and filter, write nothing
"""
from __future__ import annotations

import html
import json
import math
import re
import time
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path
from typing import Callable, Iterable

from pipeline import settings
from pipeline.store import (HttpError, Paths, append_jsonl, arxiv_from_doi, candidate_key, http_get,
                            library_identities, norm_arxiv, norm_doi, read_jsonl, record_identities)

Fetch = Callable[[str], bytes]

# --------------------------------------------------------------------------- #
# cheap filter and replicability guess (title + abstract, case-insensitive)
# --------------------------------------------------------------------------- #
# A paper is kept only if it mentions at least one of these (a tradable rule).
KEEP_TERMS = [
    r"strateg(y|ies)", r"portfolios?", r"anomal(y|ies)", r"predict\w*", r"momentum", r"\bcarry\b(?! out)",
    r"trading rules?", r"market timing", r"timing", r"trend", r"reversals?", r"allocation",
    r"factors?", r"risk premi(um|a)", r"seasonal\w*", r"back-?test\w*", r"out-of-sample",
    r"sharpe", r"excess returns?", r"abnormal returns?", r"alpha",
    r"pairs? trading", r"arbitrage", r"overnight", r"next[- ]day", r"technical (analysis|indicators?)",
    r"(stock|index|market|equity|asset|currency|bitcoin|crypto\w*) returns?",
]
# Pure theory and option-pricing maths. A paper with any of these is dropped unless it
# has at least THEORY_OVERRIDE keep terms.
THEORY_TERMS = [
    r"option pricing", r"black-?scholes", r"partial differential", r"\bpdes?\b", r"theorems?",
    r"we prove", r"existence and uniqueness", r"malliavin", r"l[eé]vy process", r"stochastic control",
    r"hamilton-jacobi", r"viscosity solutions?", r"mean-field games?", r"equilibri(um|a)",
    r"pricing kernel", r"martingale measure", r"american options?", r"barrier options?",
    r"exotic options?", r"\bxva\b", r"\bcva\b", r"insurance", r"actuarial", r"rough volatility",
    r"optimal execution", r"market making", r"market makers?",
]
THEORY_OVERRIDE = 3
# Data the engine can get for free (Yahoo daily closes of ETFs, indices, FX, futures proxies).
FREE_TERMS = [
    r"\betfs?\b", r"exchange[- ]traded", r"\bindex\b", r"\bindices\b", r"s&p ?500", r"futures",
    r"currenc(y|ies)", r"\bfx\b", r"foreign exchange", r"exchange rates?", r"commodit(y|ies)",
    r"treasur(y|ies)", r"\bbonds?\b", r"\bvix\b", r"macro\w*", r"sectors?", r"countr(y|ies)",
    r"asset class(es)?", r"multi-asset", r"\bgold\b", r"\boil\b", r"bitcoin", r"cryptocurrenc\w*",
    r"\breits?\b", r"equity index", r"stock market index", r"market portfolio",
]
# Data that is not free: CRSP/Compustat stock cross-sections, intraday, text, options...
NOT_FREE_TERMS = [
    r"\bcrsp\b", r"compustat", r"i/b/e/s", r"\bibes\b", r"\btaq\b", r"intraday", r"high[- ]frequency",
    r"tick(-by-tick| data)", r"limit order", r"order book", r"order flow", r"\b13f\b", r"analysts?",
    r"earnings (announcement|surprise)s?", r"textual", r"text analysis", r"\bnews\b", r"sentiment",
    r"twitter", r"social media", r"satellite", r"alternative data", r"options? data", r"optionmetrics",
    r"implied volatilit(y|ies)", r"individual stocks?", r"cross[- ]section of (stock|equity) returns",
    r"stock[- ]level", r"firm[- ]level", r"accounting", r"book-to-market", r"insider", r"short interest",
    r"mutual funds?", r"hedge funds?", r"fund holdings", r"corporate bonds?", r"\bcds\b", r"private equity",
    r"\d+-minute", r"minute-level", r"limit order books?", r"\ba-shares?\b", r"\bfirms?\b", r"\besg\b",
    r"convertible bonds?", r"\boptions\b", r"perpetuals?", r"stock[- ]specific",
]
# Sources without subject data (SSRN) need at least settings.SSRN_MIN_STRONG_TERMS of these.
STRONG_TERMS = [
    r"trading strateg(y|ies)", r"(long|short)[- /]short", r"sharpe ratio", r"momentum", r"anomal(y|ies)",
    r"(excess|abnormal|risk-adjusted) returns?", r"\balpha\b", r"factor (model|returns?|premi\w*|investing|timing)",
    r"return predictab\w*", r"predict\w* (stock|equity|market|asset|bond|currency|index) returns?",
    r"market timing", r"back-?test\w*", r"out-of-sample", r"risk premi(um|a)",
    r"(stock|equity|bond|currency|crypto\w*|bitcoin|futures|commodity|index|etf) returns?",
    r"cross-section of (stock |expected )?returns", r"portfolio (sorts?|returns?|strateg\w*)", r"trading rules?",
    r"mean[- ]reversion", r"reversals?", r"pairs trading", r"carry trade", r"trend[- ]following",
    r"volatility (timing|managed|targeting|risk premium)", r"stock market", r"hedge funds?",
    r"quantitative (investing|trading)", r"technical (analysis|indicators?)",
]
# Ranked down (not dropped): models that need training pipelines the engine does not allow
# (only numpy/pandas, deterministic, prices only), and papers about research tooling.
HARD_TO_CODE_TERMS = [
    r"deep learning", r"neural networks?", r"reinforcement learning", r"\bllms?\b", r"large language models?",
    r"transformers?", r"graph (neural|attention)", r"\bagents?\b", r"generative", r"diffusion models?",
    r"\bgans?\b", r"timegan", r"autoencoders?", r"quantum", r"foundation models?",
]
# Words in the TITLE that suggest an empirical trading rule (ranked up).
TITLE_TERMS = [
    r"strateg(y|ies)", r"momentum", r"timing", r"rotation", r"allocation", r"anomal(y|ies)", r"\bcarry\b",
    r"trend", r"seasonal\w*", r"reversals?", r"factor investing", r"returns", r"premi(um|a)", r"risk parity",
    r"volatility (targeting|managed|timing)",
]

# Active trading (ranked up) vs. passive allocation / rotation (ranked down), from title + abstract.
# The library favours strategies that trade on a signal over "investing with extra steps".
ACTIVE_TERMS = [
    r"mean[- ]reversion", r"reversals?", r"pairs? trading", r"statistical arbitrage", r"cointegrat\w*",
    r"short[- ]term", r"intraday", r"overnight", r"breakouts?", r"technical (analysis|trading|indicators?|rules?)",
    r"moving averages?", r"trend[- ]following", r"time[- ]series momentum", r"long[- /]short", r"market[- ]neutral",
    r"trading (rules?|signals?|strateg(y|ies))", r"\bspreads?\b", r"\bgaps?\b", r"volatility (timing|targeting|managed)",
    r"\bcarry\b(?! out)", r"anomal(y|ies)", r"calendar effects?", r"day[- ]of[- ]the[- ]week", r"turn[- ]of[- ]the[- ]month",
]
PASSIVE_TERMS = [
    r"asset allocation", r"(sector|style|country|industry) rotation", r"\brotation\b", r"risk parity",
    r"portfolio (optimi[sz]ation|construction|selection)", r"mean[- ]variance", r"60/40", r"buy[- ]and[- ]hold",
    r"diversification", r"strategic allocation", r"life[- ]?cycle", r"glide ?path", r"retirement",
    r"minimum[- ]variance", r"equal[- ]weight\w*", r"rebalancing",
    # rules that stay long the market and only change how much (benchmark look-alikes; owner 2026-12-16)
    r"volatility[- ](target\w*|managed|scal\w*|timing)", r"risk[- ]budget\w*", r"maximum diversification",
    r"black[- ]litterman", r"hierarchical risk", r"kelly",
]


# Not papers: automatic log dumps deposited as "research" (2026-12-17: Zenodo "LAB #5481 ... TG AUTO:
# CHAMPION PIPELINE" records forwarded from a trading bot's chat; one took 3 hours of a run).
JUNK_PATTERNS = [r"^lab #\d+", r"auto-forwarded from the telegram", r"\btg auto:"]


def is_junk(rec: dict) -> bool:
    """A record that is an automatic log dump rather than a paper (never queued or processed)."""
    text = f"{rec.get('title') or ''}\n{rec.get('abstract') or ''}".lower()
    return bool(_hits(JUNK_PATTERNS, text))


# "Volatility dial" papers: stay in the market and only change how much (owner, 2026-12-17:
# "always moved to the end of the queue ... only done if they're still there after EVERYTHING
# is processed"). See is_vol_dial.
VOL_DIAL_TERMS = [
    r"volatility[- ](target\w*|managed|scal\w*|timing)", r"vol[- ]target\w*", r"target(ed|ing)? volatility",
    r"risk[- ]parity", r"risk[- ]budget\w*", r"maximum diversification", r"minimum[- ]variance",
    r"hierarchical risk", r"kelly", r"black[- ]litterman", r"leverage (timing|management)",
]
# Signals that make a paper more than a volatility dial (any one of them keeps it in its normal place).
_SIGNAL_TERMS = [t for t in ACTIVE_TERMS if not t.startswith(r"volatility")] + [
    r"momentum", r"\bvalue (premium|stocks?|factor|strateg\w*)", r"factor (investing|premi\w*|timing)",
    r"predictab\w*", r"sentiment", r"earnings",
]


# Allocation / portfolio / rotation papers (owner, 2026-12-21: "allocation, portfolio, or sector etf
# rotation stuff should get shoved to the back of the queue so creative strategies centered around
# phenomena are pushed"). Momentum or trend used to pick ETFs does not save a paper from this tier;
# only a phenomenon does (_PHENOMENON_TERMS). See is_allocation.
ALLOCATION_TERMS = [
    r"asset allocation", r"tactical allocation", r"(sector|style|country|industry|factor|asset[- ]class) rotation",
    r"\brotation (strateg\w*|model)", r"\betf rotation", r"portfolio (optimi[sz]ation|construction|selection|choice)",
    r"mean[- ]variance", r"60/40", r"strategic allocation", r"life[- ]?cycle", r"glide ?path", r"retirement",
    r"robo[- ]advis\w*", r"dual momentum", r"(optimal|dynamic) (portfolio|allocation)", r"portfolio weights?",
    r"(equal|inverse[- ]volatility)[- ]weight\w*", r"tactical (sector |asset |strategy )?allocation",
    r"portfolio allocation", r"\b1/n\b", r"naive diversification",
    r"(international|country|industry|portfolio) diversification", r"strategic and tactical",
    r"passive investing", r"covariance (matri\w*|estimat\w*)",
]
_PHENOMENON_TERMS = [
    r"mean[- ]reversion", r"reversals?", r"pairs? trading", r"statistical arbitrage", r"cointegrat\w*",
    r"intraday", r"overnight", r"breakouts?", r"\bgaps?\b", r"long[- /]short", r"market[- ]neutral",
    r"\bcarry\b(?! out)", r"anomal(y|ies)", r"calendar", r"seasonal\w*", r"day[- ]of[- ]the[- ]week",
    r"turn[- ]of[- ]the[- ]month", r"holiday", r"earnings", r"announcement", r"\bevents?\b", r"sentiment",
    r"news", r"lead[- ]lag", r"post[- ]\w+ drift", r"overreaction", r"underreaction", r"short interest",
    r"insider", r"options? expir\w*", r"index (inclusion|rebalanc\w*|addition)",
]


def is_allocation(rec: dict) -> bool:
    """A paper about allocating a portfolio (asset allocation, portfolio optimisation, sector / ETF
    rotation) without a market phenomenon to trade. Processed after every other paper (process.pending).

    The title decides first: an allocation title is saved only by a phenomenon in the title, since
    abstracts of allocation papers often mention news, earnings or anomalies in passing. An
    allocation term only in the abstract is saved by a phenomenon anywhere."""
    title = (rec.get("title") or "").lower()
    text = f"{title}\n{rec.get('abstract') or ''}".lower()
    if _hits(ALLOCATION_TERMS, title):
        return not _hits(_PHENOMENON_TERMS, title)
    return bool(_hits(ALLOCATION_TERMS, text)) and not _hits(_PHENOMENON_TERMS, text)


def is_vol_dial(rec: dict) -> bool:
    """A paper whose rule is mainly a volatility / risk dial on a portfolio (volatility
    targeting, risk parity, Kelly, ...) with no trading signal of its own.

    These go to the very end of the queue (process.pending), after classics and new papers.
    """
    text = f"{rec.get('title') or ''}\n{rec.get('abstract') or ''}".lower()
    return bool(_hits(VOL_DIAL_TERMS, text)) and not _hits(_SIGNAL_TERMS, text)


def style_score(title: str, abstract: str) -> float:
    """Ranking adjustment for active vs passive papers: +1.5 per active term (max +4.5),
    -2 per passive term (max -4)."""
    text = f"{title or ''}\n{abstract or ''}".lower()
    return 1.5 * min(len(_hits(ACTIVE_TERMS, text)), 3) - 2.0 * min(len(_hits(PASSIVE_TERMS, text)), 2)


def _hits(patterns: list[str], text: str) -> list[str]:
    """The patterns that occur in ``text`` (each counted once), as their first matched text."""
    out = []
    for p in patterns:
        m = re.search(p, text)
        if m:
            out.append(m.group(0))
    return out


# A paper we can probably copy exactly: it names a market the engine trades and a rule its authors tested,
# needs no data we lack and no trained model, and is not about a foreign stock market (settings.ARCHIVE_QUERIES
# has the measurement).
OWN_MARKET_TERMS = [
    r"\betfs?\b", r"exchange[- ]traded fund", r"\bfutures\b", r"bitcoin", r"crypto", r"ethereum", r"currenc(y|ies)",
    r"exchange rates?", r"carry trade", r"\bfx\b", r"s&p ?500", r"\bspy\b", r"(index|market) timing", r"dow jones", r"nasdaq",
]
TESTED_RULE_TERMS = [r"back-?test", r"trading strateg", r"trading rule", r"sharpe"]
FOREIGN_TERMS = [
    r"chin(a|ese)", r"\bindia", r"japan", r"korea", r"taiwan", r"europe", r"emerging", r"brazil", r"turk(ey|ish)", r"vietnam",
    r"pakistan", r"africa",
]


def is_copyable(rec: dict) -> bool:
    """Does the paper's title or abstract promise an exact copy (see OWN_MARKET_TERMS)?"""
    text = f"{rec.get('title') or ''}\n{rec.get('abstract') or ''}".lower()
    return (all(_hits(terms, text) for terms in (OWN_MARKET_TERMS, TESTED_RULE_TERMS))
            and not any(_hits(terms, text) for terms in (FOREIGN_TERMS, NOT_FREE_TERMS, HARD_TO_CODE_TERMS)))


def assess(title: str, abstract: str, strict: bool = False) -> dict:
    """Cheap filter + replicability guess for one paper.

    Returns ``{"kept", "reason", "keep_hits", "theory_hits", "free_hits",
    "not_free_hits", "replicability"}`` where replicability is likely_free,
    likely_not_free or unknown. ``strict`` (sources without subject data, i.e. SSRN)
    also needs settings.SSRN_MIN_STRONG_TERMS of STRONG_TERMS.
    """
    text = f"{title or ''}\n{abstract or ''}".lower()
    keep = _hits(KEEP_TERMS, text)
    theory = _hits(THEORY_TERMS, text)
    free = _hits(FREE_TERMS, text)
    not_free = _hits(NOT_FREE_TERMS, text)
    if not_free:
        rep = "likely_not_free"
    elif free:
        rep = "likely_free"
    else:
        rep = "unknown"
    if not (abstract or "").strip():
        kept, reason = False, "no abstract"
    elif is_junk({"title": title, "abstract": abstract}):
        kept, reason = False, "automatic log dump, not a paper"
    elif not keep:
        kept, reason = False, "no tradable-rule keywords"
    elif theory and len(keep) < THEORY_OVERRIDE:
        kept, reason = False, f"theory/option-pricing terms: {', '.join(theory[:3])}"
    elif rep == "likely_not_free" and not settings.QUEUE_NOT_FREE:
        kept, reason = False, f"{NOT_FREE_REASON}: {', '.join(not_free[:3])}"
    elif strict and len(_hits(STRONG_TERMS, text)) < settings.SSRN_MIN_STRONG_TERMS:
        kept, reason = False, f"fewer than {settings.SSRN_MIN_STRONG_TERMS} strong finance terms"
    else:
        kept, reason = True, "keywords: " + ", ".join(keep[:5])
    return {"kept": kept, "reason": reason, "keep_hits": keep, "theory_hits": theory,
            "free_hits": free, "not_free_hits": not_free, "replicability": rep,
            "hard_hits": _hits(HARD_TO_CODE_TERMS, text),
            "title_hits": _hits(TITLE_TERMS, (title or "").lower())}


def is_top_source(rec: dict) -> bool:
    """SSRN, arXiv or a journal in settings.TOP_JOURNALS (ranking only, never a filter)."""
    journal = (rec.get("journal") or "").lower()
    return (rec.get("source") == "ssrn" or bool(rec.get("arxiv_id")) or "ssrn" in journal
            or any(j in journal for j in settings.TOP_JOURNALS))


COPYABLE_BONUS = 10.0


def priority(rec: dict) -> float:
    """Processing order (higher first).

    likely_free first; then empirical-rule words in the title, keywords, free-data
    words, open full text (arXiv or an open-access PDF: extraction works far better
    from the paper than from the abstract) and citations; papers that promise an exact copy
    (:func:`is_copyable`) come before nearly all others; active trading papers are
    ranked up and passive allocation / rotation papers down (:func:`style_score`);
    papers built on ML training pipelines are ranked down. Papers queued by hand
    (``pipeline add``) come first.
    """
    if rec.get("added_by_hand"):
        return 100.0
    score = {"likely_free": 10.0, "unknown": 5.0}.get(rec.get("replicability"), 0.0)
    score += 1.5 if (rec.get("arxiv_id") or rec.get("pdf_url")) else 0.0
    score += 2.5 if is_top_source(rec) else 0.0
    score += COPYABLE_BONUS if is_copyable(rec) else 0.0
    score += 2.0 * min(len(rec.get("title_hits") or []), 2)
    score += min(len(rec.get("keep_hits") or []), 6) * 0.5
    score += min(len(rec.get("free_hits") or []), 3) * 0.5
    score -= 4.0 if rec.get("hard_hits") else 0.0
    score += style_score(rec.get("title", ""), rec.get("abstract", ""))
    score += math.log1p(rec.get("cited_by_count") or 0) / 2
    return round(score, 3)


# --------------------------------------------------------------------------- #
# arXiv
# --------------------------------------------------------------------------- #
ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV = "{http://arxiv.org/schemas/atom}"


def _clean(s: str | None) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def arxiv_url(start: int = 0, max_results: int = settings.ARXIV_MAX_RESULTS, year: int | None = None) -> str:
    """arXiv API query for the q-fin categories, newest submissions first (of one ``year``)."""
    q = " OR ".join(f"cat:{c}" for c in settings.ARXIV_CATEGORIES)
    if year:
        q = f"({q}) AND submittedDate:[{year}01010000 TO {year}12312359]"
    params = {"search_query": q, "sortBy": "submittedDate", "sortOrder": "descending",
              "start": start, "max_results": max_results}
    return f"{settings.ARXIV_API}?{urllib.parse.urlencode(params)}"


def parse_arxiv(xml_bytes: bytes) -> list[dict]:
    """Atom feed from the arXiv API -> paper records."""
    root = ET.fromstring(xml_bytes)
    out = []
    for e in root.findall(f"{ATOM}entry"):
        raw_id = _clean(e.findtext(f"{ATOM}id"))
        aid = norm_arxiv(raw_id)
        if not aid or "/api/errors" in raw_id:  # the API answers an unknown id with an error entry
            continue
        published = _clean(e.findtext(f"{ATOM}published"))[:10]
        pdf = next((l.get("href") for l in e.findall(f"{ATOM}link") if l.get("title") == "pdf"), None)
        prim = e.find(f"{ARXIV}primary_category")
        out.append({
            "source": "arxiv",
            "title": _clean(e.findtext(f"{ATOM}title")),
            "authors": [_clean(a.findtext(f"{ATOM}name")) for a in e.findall(f"{ATOM}author")],
            "year": int(published[:4]) if published[:4].isdigit() else None,
            "published": published or None,
            "abstract": _clean(e.findtext(f"{ATOM}summary")),
            "doi": norm_doi(e.findtext(f"{ARXIV}doi")),
            "arxiv_id": aid,
            "openalex_id": None,
            "url": f"https://arxiv.org/abs/{aid}",
            "pdf_url": pdf or f"https://arxiv.org/pdf/{aid}",
            "journal": _clean(e.findtext(f"{ARXIV}journal_ref")) or None,
            "cited_by_count": None,
            "categories": [c.get("term") for c in e.findall(f"{ATOM}category")],
            "primary_category": prim.get("term") if prim is not None else None,
        })
    return out


def fetch_arxiv(fetch: Fetch = http_get, today: date | None = None, pause_s: float = 3.0) -> list[dict]:
    """Newest q-fin papers, paging back to settings.DISCOVER_DAYS ago (at most ARXIV_MAX_PAGES calls).

    arXiv asks for a few seconds between API calls (``pause_s``).
    """
    oldest = ((today or date.today()) - timedelta(days=settings.DISCOVER_DAYS)).isoformat()
    out: list[dict] = []
    for page in range(settings.ARXIV_MAX_PAGES):
        if page:
            time.sleep(pause_s)
        try:
            got = parse_arxiv(fetch(arxiv_url(start=page * settings.ARXIV_MAX_RESULTS)))
        except (HttpError, ET.ParseError):
            if not page:
                raise
            break   # keep the pages already fetched; the next run looks back again
        out += got
        dates = [r["published"] for r in got if r.get("published")]
        if len(got) < settings.ARXIV_MAX_RESULTS or (dates and min(dates) < oldest):
            break
    return out


# --------------------------------------------------------------------------- #
# OpenAlex (metadata only)
# --------------------------------------------------------------------------- #
OPENALEX_SELECT = ("id,doi,display_name,publication_year,publication_date,authorships,primary_location,"
                   "best_oa_location,cited_by_count,abstract_inverted_index,type")


def openalex_url(query: str, from_date: str, sort: str, page: int = 1, free_only: bool = False) -> str:
    """OpenAlex works search (title and abstract) in the Finance subfield."""
    filt = ",".join((["open_access.is_oa:true"] if free_only else []) + [
        f"primary_topic.subfield.id:{settings.OPENALEX_SUBFIELD}",
        f"type:{settings.OPENALEX_TYPES}",
        "has_abstract:true",
        f"from_publication_date:{from_date}",
        f"title_and_abstract.search:{query.replace(',', ' ')}",
    ])
    params = {"filter": filt, "sort": sort, "per-page": settings.OPENALEX_PER_PAGE, "page": page,
              "select": OPENALEX_SELECT}
    if settings.OPENALEX_API_KEY:
        params["api_key"] = settings.OPENALEX_API_KEY
    return f"{settings.OPENALEX_API}?{urllib.parse.urlencode(params)}"


def abstract_from_index(inv: dict | None) -> str:
    """OpenAlex stores abstracts as {word: [positions]}; rebuild the text."""
    if not inv:
        return ""
    pos = [(i, w) for w, idx in inv.items() for i in idx]
    return " ".join(w for _, w in sorted(pos))


def parse_openalex(payload: dict) -> list[dict]:
    """OpenAlex /works response -> paper records."""
    out = []
    for w in payload.get("results") or []:
        doi = norm_doi(w.get("doi"))
        prim = w.get("primary_location") or {}
        landing = prim.get("landing_page_url") or ""
        aid = arxiv_from_doi(doi) or (norm_arxiv(landing) if "arxiv.org/" in landing else None)
        source = (prim.get("source") or {}).get("display_name")
        oa = w.get("best_oa_location") or {}
        out.append({
            "source": "openalex",
            "title": _clean(w.get("display_name")),
            "authors": [_clean((a.get("author") or {}).get("display_name")) for a in w.get("authorships") or []
                        if (a.get("author") or {}).get("display_name")],
            "year": w.get("publication_year"),
            "published": w.get("publication_date"),
            "abstract": _clean(abstract_from_index(w.get("abstract_inverted_index"))),
            "doi": doi,
            "arxiv_id": aid,
            "openalex_id": (w.get("id") or "").rsplit("/", 1)[-1] or None,
            "url": f"https://doi.org/{doi}" if doi else (landing or w.get("id")),
            "pdf_url": oa.get("pdf_url"),
            "journal": source,
            "cited_by_count": w.get("cited_by_count"),
            "categories": [],
            "primary_category": None,
        })
    return out


def fetch_openalex(backfill: bool, fetch: Fetch = http_get, today: date | None = None,
                   log: Callable[[str], None] = print) -> tuple[list[dict], bool]:
    """Backfill: most-cited works since BACKFILL_FROM. Daily: works of the last DISCOVER_DAYS.

    Returns (works, complete). Out of budget (HTTP 429) stops at once: complete is False.
    """
    today = today or date.today()
    if backfill:
        from_date, sort, pages = settings.BACKFILL_FROM, "cited_by_count:desc", settings.BACKFILL_PAGES
    else:
        from_date = (today - timedelta(days=settings.DISCOVER_DAYS)).isoformat()
        sort, pages = "publication_date:desc", settings.OPENALEX_DAILY_PAGES
    out, complete = [], True
    for q in settings.OPENALEX_QUERIES:
        for page in range(1, pages + 1):
            try:
                payload = json.loads(fetch(openalex_url(q, from_date, sort, page)))
            except (HttpError, ValueError) as exc:
                log(f"  openalex {q!r} page {page}: {str(exc)[:200]}")
                complete = False
                if "429" in str(exc):
                    log("  OpenAlex budget used up: stopping (a free OPENALEX_API_KEY raises it); next run tries again")
                    return out, False
                break
            recs = parse_openalex(payload)
            out += recs
            if len(recs) < settings.OPENALEX_PER_PAGE:
                break
    return out, complete


# --------------------------------------------------------------------------- #
# SSRN through Crossref (metadata only)
# --------------------------------------------------------------------------- #
def crossref_url(from_date: str, cursor: str = "*") -> str:
    """SSRN works (DOI prefix 10.2139) registered at Crossref since ``from_date``."""
    params = {"filter": f"from-created-date:{from_date}", "rows": settings.CROSSREF_ROWS, "cursor": cursor,
              "select": "DOI,title,abstract,author,created,URL"}
    return f"{settings.CROSSREF_SSRN_API}?{urllib.parse.urlencode(params)}"


def _text(s: str | None) -> str:
    """Crossref text: JATS tags removed, HTML entities decoded (some are encoded twice)."""
    s = re.sub(r"<[^>]+>", " ", s or "")
    for _ in range(2):
        s = html.unescape(s)
    return _clean(s.replace("\xa0", " "))


def parse_crossref(payload: dict) -> list[dict]:
    """Crossref /works response (SSRN) -> paper records."""
    out = []
    for w in (payload.get("message") or {}).get("items") or []:
        doi = norm_doi(w.get("DOI"))
        parts = ((w.get("created") or {}).get("date-parts") or [[None]])[0]
        posted = "-".join(f"{p:02d}" if i else str(p) for i, p in enumerate(parts)) if len(parts) == 3 else None
        out.append({
            "source": "ssrn",
            "title": _text((w.get("title") or [""])[0]),
            "authors": [_clean(f"{a.get('given', '')} {a.get('family', '')}") for a in w.get("author") or []
                        if a.get("family")],
            "year": parts[0] if parts and parts[0] else None,
            "published": posted,
            "abstract": _text(w.get("abstract")),
            "doi": doi,
            "arxiv_id": None,
            "openalex_id": None,
            "url": f"https://doi.org/{doi}" if doi else w.get("URL"),
            "pdf_url": None,     # SSRN PDFs are never downloaded (CLAUDE.md rule 5)
            "journal": "SSRN",
            "cited_by_count": None,
            "categories": [],
            "primary_category": None,
        })
    return out


def fetch_ssrn(from_date: str, fetch: Fetch = http_get, max_pages: int = 20) -> list[dict]:
    """SSRN papers registered since ``from_date`` (Crossref cursor paging)."""
    out: list[dict] = []
    cursor = "*"
    for _ in range(max_pages):
        payload = json.loads(fetch(crossref_url(from_date, cursor)))
        got = parse_crossref(payload)
        out += got
        cursor = (payload.get("message") or {}).get("next-cursor")
        if len(got) < settings.CROSSREF_ROWS or not cursor:
            break
    return out


# --------------------------------------------------------------------------- #
# the archive: older papers, every part searched once
# --------------------------------------------------------------------------- #
def _arxiv_year(year: int, fetch: Fetch, pause_s: float) -> list[dict]:
    """Every q-fin paper of one year."""
    out: list[dict] = []
    while True:
        time.sleep(pause_s)
        got = parse_arxiv(fetch(arxiv_url(start=len(out), year=year)))
        out += got
        if len(got) < settings.ARXIV_MAX_RESULTS:
            return out


def _openalex_archive(query: str, fetch: Fetch) -> list[dict]:
    """The most cited papers with a free full text for one question."""
    out: list[dict] = []
    for page in range(1, settings.ARCHIVE_PAGES + 1):
        got = parse_openalex(json.loads(fetch(openalex_url(query, "1990-01-01", "cited_by_count:desc", page, free_only=True))))
        out += got
        if len(got) < settings.OPENALEX_PER_PAGE:
            break
    return out


def search_archive(paths: Paths, fetch: Fetch = http_get, today: date | None = None, pause_s: float = 3.0,
                   log: Callable[[str], None] = print) -> int:
    """Queue the older papers that look exactly copyable. Each part (a year of arXiv, a question to OpenAlex)
    is noted in queue/archive.jsonl once it is through; one that fails is asked again by the next run.
    Returns how many papers were queued."""
    today = today or date.today()
    done = {r["part"] for r in read_jsonl(paths.archive)}
    parts = {f"arxiv {y}": (lambda y=y: _arxiv_year(y, fetch, pause_s))
             for y in range(today.year - 1, settings.ARCHIVE_FIRST_YEAR - 1, -1)}
    parts |= {f"openalex {q}": (lambda q=q: _openalex_archive(q, fetch)) for q in settings.ARCHIVE_QUERIES}
    queued, silent = 0, set()
    for part, search in parts.items():
        source = part.split()[0]
        if part in done or source in silent:
            continue
        try:
            got = search()
        except (HttpError, ET.ParseError, ValueError) as exc:
            log(f"  archive, {part}: {str(exc)[:200]}; the next run tries again")
            silent.add(source)
            continue
        cands, seen, _ = triage(got, paths, today, copyable_only=True)
        append_jsonl(paths.seen, seen)
        append_jsonl(paths.candidates, cands)
        append_jsonl(paths.archive, [{"part": part, "date": today.isoformat(), "found": len(got), "new": len(seen),
                                      "queued": len(cands)}])
        queued += len(cands)
        log(f"  archive, {part}: {len(got)} papers, {len(seen)} new, {len(cands)} queued")
    return queued


# --------------------------------------------------------------------------- #
# dedupe + filter + write
# --------------------------------------------------------------------------- #
def triage(records: Iterable[dict], paths: Paths, today: date | None = None,
           copyable_only: bool = False) -> tuple[list[dict], list[dict], int]:
    """Drop known papers, assess the rest. Returns (new candidates, new seen records, n duplicates).
    ``copyable_only``: keep only what looks exactly copyable (the archive)."""
    today_s = (today or date.today()).isoformat()
    known = library_identities(paths.strategies)
    for rec in read_jsonl(paths.seen) + read_jsonl(paths.candidates):
        known |= record_identities(rec)
    cands, seen, dupes = [], [], 0
    for rec in records:
        ids = record_identities(rec)
        if not ids or ids & known:
            dupes += 1
            continue
        known |= ids
        a = assess(rec.get("title", ""), rec.get("abstract", ""), strict=rec.get("source") == "ssrn")
        if copyable_only and a["kept"] and not (is_copyable(rec) and not is_allocation(rec) and not is_vol_dial(rec)):
            a = a | {"kept": False, "reason": ARCHIVE_REASON}
        key = candidate_key(rec)
        seen.append({"key": key, "doi": rec.get("doi"), "arxiv_id": rec.get("arxiv_id"), "title": rec.get("title"),
                     "source": rec.get("source"), "kept": a["kept"], "reason": a["reason"],
                     "replicability": a["replicability"], "date": today_s})
        if a["kept"]:
            cands.append(make_candidate(rec, a, today_s))
    return cands, seen, dupes


def make_candidate(rec: dict, a: dict, today_s: str) -> dict:
    """A candidates.jsonl record from a paper record and its :func:`assess` result."""
    cand = dict(rec, key=candidate_key(rec), discovered=today_s, **{k: a[k] for k in
                ("keep_hits", "free_hits", "not_free_hits", "hard_hits", "title_hits", "replicability")})
    cand["priority"] = priority(cand)
    return cand


ARCHIVE_REASON = "older paper, no exact copy expected"
NOT_FREE_REASON = "likely needs data that is not free"


def requeue_skipped(paths: Paths | None = None, fetch: Fetch = http_get, today: date | None = None,
                    log: Callable[[str], None] = print) -> int:
    """Queue papers that seen.jsonl records as held back for needing non-free data, if the
    current settings keep them (``settings.QUEUE_NOT_FREE``). seen.jsonl has no abstracts, so
    the papers are fetched again: arXiv in batches of 100 ids, OpenAlex in batches of 50 DOIs.
    Returns how many were queued.
    """
    paths = paths or Paths.default()
    today_s = (today or date.today()).isoformat()
    queued = {c["key"] for c in read_jsonl(paths.candidates)}
    held = {s["key"]: s for s in read_jsonl(paths.seen)
            if not s.get("kept") and str(s.get("reason", "")).startswith(NOT_FREE_REASON) and s["key"] not in queued}
    arxiv_ids = [k.split(":", 1)[1] for k in held if k.startswith("arxiv:")]
    dois = [k.split(":", 1)[1] for k in held if k.startswith("doi:")]
    records: list[dict] = []
    for i in range(0, len(arxiv_ids), 100):
        chunk = arxiv_ids[i:i + 100]
        url = f"{settings.ARXIV_API}?{urllib.parse.urlencode({'id_list': ','.join(chunk), 'max_results': len(chunk)})}"
        try:
            records += parse_arxiv(fetch(url))
        except (HttpError, ET.ParseError) as exc:
            log(f"  arXiv batch {i // 100 + 1}: {exc}")
    for i in range(0, len(dois), 50):
        params = {"filter": "doi:" + "|".join(dois[i:i + 50]), "per-page": 50, "select": OPENALEX_SELECT}
        if settings.OPENALEX_API_KEY:
            params["api_key"] = settings.OPENALEX_API_KEY
        try:
            records += parse_openalex(json.loads(fetch(f"{settings.OPENALEX_API}?{urllib.parse.urlencode(params)}")))
        except (HttpError, ValueError) as exc:
            log(f"  OpenAlex batch {i // 50 + 1}: {exc}")
    new = []
    for rec in records:
        key = candidate_key(rec)
        if key not in held or key in queued:
            continue
        a = assess(rec.get("title", ""), rec.get("abstract", ""))
        if a["kept"]:
            queued.add(key)
            new.append(make_candidate(rec, a, today_s))
    append_jsonl(paths.candidates, new)
    log(f"{len(held)} papers held back for non-free data, {len(records)} fetched again, {len(new)} queued")
    return len(new)


def _stamp(paths: Paths, name: str) -> Path:
    """Gitignored file holding the last day a once-a-day source was searched completely."""
    return paths.root / "data" / "cache" / f"{name}_daily.txt"


def _last_day(paths: Paths, name: str) -> str | None:
    p = _stamp(paths, name)
    return p.read_text().strip() if p.exists() else None


def _mark_day(paths: Paths, name: str, day: str) -> None:
    p = _stamp(paths, name)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(day)


def run(paths: Paths | None = None, backfill: bool = False,
        sources: tuple[str, ...] = ("arxiv", "openalex", "ssrn"),
        dry_run: bool = False, fetch: Fetch = http_get, today: date | None = None,
        log: Callable[[str], None] = print) -> dict:
    """Fetch, triage and append. Returns a summary dict.

    arXiv is searched on every run; OpenAlex and SSRN (Crossref) once a day, since they update
    daily and OpenAlex's free budget is small.
    """
    paths = paths or Paths.default()
    today = today or date.today()
    day = today.isoformat()
    records: list[dict] = []
    if "arxiv" in sources and not backfill:
        try:
            got = fetch_arxiv(fetch, today, pause_s=3.0 if fetch is http_get else 0.0)
            log(f"arXiv: {len(got)} papers")
            records += got
        except (HttpError, ET.ParseError) as exc:
            log(f"arXiv failed: {exc}")
    if "openalex" in sources and not backfill and _last_day(paths, "openalex") == day:
        log("OpenAlex: already searched today")
    elif "openalex" in sources:
        got, complete = fetch_openalex(backfill, fetch, today, log)
        log(f"OpenAlex: {len(got)} works{' (backfill)' if backfill else ''}")
        records += got
        if complete and not backfill and not dry_run:
            _mark_day(paths, "openalex", day)
    last = _last_day(paths, "ssrn")
    if "ssrn" in sources and not backfill and last == day:
        log("SSRN: already searched today")
    elif "ssrn" in sources and not backfill:
        # from two days before the last complete search (late registrations), at most DISCOVER_DAYS back
        oldest = today - timedelta(days=settings.DISCOVER_DAYS)
        start = max(oldest, date.fromisoformat(last) - timedelta(days=2)) if last else oldest
        try:
            got = fetch_ssrn(start.isoformat(), fetch)
            log(f"SSRN (Crossref): {len(got)} papers registered since {start}")
            records += got
            if not dry_run:
                _mark_day(paths, "ssrn", day)
        except (HttpError, ValueError) as exc:
            log(f"SSRN (Crossref) failed: {str(exc)[:200]}; next run tries again")
    cands, seen, dupes = triage(records, paths, today)
    by_rep: dict[str, int] = {}
    for c in cands:
        by_rep[c["replicability"]] = by_rep.get(c["replicability"], 0) + 1
    summary = {"fetched": len(records), "duplicates": dupes, "new": len(seen), "kept": len(cands),
               "by_replicability": by_rep}
    if not dry_run:
        append_jsonl(paths.seen, seen)
        append_jsonl(paths.candidates, cands)
    log(f"{len(records)} fetched, {dupes} already known, {len(seen)} new, {len(cands)} kept "
        f"({', '.join(f'{k} {v}' for k, v in sorted(by_rep.items())) or 'none'})"
        + (" [dry run: nothing written]" if dry_run else ""))
    return summary
