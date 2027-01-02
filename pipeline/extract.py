"""Stage 2, extract: paper -> meta.json draft (Claude, prompt in prompts/extract.md).

Claude answers with an envelope ``{decision, reason, meta, notes_for_coder,
reported}``. The draft is then normalised (fields the AI must not decide are
forced: origin, verified, citation_verified, added, identifiers taken from the
discovery record) and checked against schemas/meta.schema.json. For an active
strategy, every instrument is also checked for enough Yahoo history before any
code is written. Every rule must come with the words of the paper that state it, which
are looked up in its text (:func:`evidence_of`). Problems are sent back for up to META_REPAIR_ROUNDS repairs.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Callable

from engine import calendar as cal
from engine import config
from engine.interface import ACCOUNT_ITEMS
from engine.loader import StrategyEntry
from engine.validate import check_meta_schema
from pipeline import audit, check, settings, texts
from pipeline.llm import LLM, ParseError, extract_json

TickerCheck = Callable[[list[str]], list[str]]
DECISIONS = ("replicate", "not_replicable", "reject")
AI_NOTE = "AI-extracted, not yet checked by a person: "


@dataclass
class ExtractResult:
    """Outcome of the extract stage for one candidate."""

    decision: str | None                 # replicate | not_replicable | reject | None (failed)
    meta: dict | None
    reason: str
    notes_for_coder: str = ""
    reported: dict | None = None         # figures the AI found (for the review note)
    attempts: int = 0
    problems: list[str] = field(default_factory=list)   # last problems if it failed
    variants: list[dict] = field(default_factory=list)  # other distinct strategies in the paper: {name, description}
    evidence: list[str] = field(default_factory=list)   # where each rule comes from (evidence_of)
    mistakes: list[str] = field(default_factory=list)   # what the second reader found (check.py), before the correction


# --------------------------------------------------------------------------- #
# prompts
# --------------------------------------------------------------------------- #
def _schema() -> dict:
    return json.loads((config.SCHEMA_DIR / "meta.schema.json").read_text(encoding="utf-8"))


def fill(template: str, **values: str) -> str:
    """Replace ``{{NAME}}`` placeholders."""
    for k, v in values.items():
        template = template.replace("{{" + k + "}}", v)
    return template


def system_prompt(today: date) -> str:
    """prompts/extract.md with the schema, an example and the engine limits filled in."""
    example = (config.STRATEGIES_DIR / "gtaa-faber-2007" / "meta.json").read_text(encoding="utf-8").strip()
    return fill((settings.PROMPTS_DIR / "extract.md").read_text(encoding="utf-8"),
                SCHEMA=json.dumps(_schema(), indent=1), EXAMPLE_META=example, TODAY=today.isoformat(),
                OOS_START=config.OOS_START, DATA_START=config.DATA_START,
                TICKER_FROM=settings.TICKER_HISTORY_FROM, MAX_GROSS=f"{config.MAX_GROSS_LEVERAGE:g}",
                LATEST_FROM=latest_first_price(today), MIN_YEARS=str(config.MIN_BACKTEST_YEARS),
                OOS_YEAR=config.OOS_START[:4],
                COST_BPS=f"{config.COST_BPS:g}", SHORT_PCT=f"{config.SHORT_BORROW_BPS / 100:g}",
                HARD_SHORT_PCT=f"{config.HARD_TO_BORROW_BPS / 100:g}", BORROW_PCT=f"{config.BORROW_SPREAD_BPS / 100:g}", MAX_VARIANTS=str(settings.MAX_VARIANTS_PER_PAPER),
                CRYPTO_FROM=settings.CRYPTO_TICKER_HISTORY_FROM, CRYPTO_COST_BPS=f"{config.CRYPTO_COST_BPS:g}",
                CRYPTO_BORROW_PCT=f"{config.CRYPTO_BORROW_SPREAD_BPS / 100:g}",
                ACCOUNT_ITEMS=", ".join(ACCOUNT_ITEMS),
                CRYPTO_INTRADAY=", ".join(config.CRYPTO_INTRADAY_TICKERS),
                FX_CURRENCIES=", ".join(config.FOREX_CURRENCIES), FX_COST_BPS=f"{config.FOREX_COST_BPS:g}",
                FX_MARKUP_PCT=f"{config.FOREX_FINANCING_SPREAD_BPS / 100:g}",
                FUTURES=futures_paragraph(), FUTURES_WORD=" (or futures)" if futures_ok() else "")


def futures_ok() -> bool:
    """True if futures data is on this machine (the private data vault), so Claude may use futures."""
    from engine import futures
    return futures.available()


def futures_paragraph() -> str:
    """The extract prompt's futures bullet, or nothing when there is no futures data here."""
    if not futures_ok():
        return ""
    markets = ", ".join(f"{r}=F {name}" for r, (name, _) in config.FUTURES_ROOTS.items())
    return (
        "- **Futures** are supported with CME's daily settlement prices from 2012, on NYSE sessions. Write a market as "
        f"its CME root plus `=F`: {markets}. `ES=F` holds the front contract (the one with the most open interest, "
        "rolled before expiry), `ES2=F` the next contract and `ES3=F` the one after. Prices are back-adjusted so every "
        "return is a real futures return with no jump at a roll, so rules must use returns, ratios and moving averages, "
        "not price levels. Weights are notional exposure (+1.0 = long futures worth 100% of NAV); positions need no "
        "cash and pay no borrow rate, so gross exposure is the leverage. The strategy can read each future's annualised "
        "roll yield (front against next contract; positive = backwardation) on the decision date and on every earlier day, so **futures carry "
        "and term-structure** strategies work directly, as do time-series momentum, trend following and cross-asset "
        "strategies. **For a paper that trades futures (commodity, bond, equity-index or currency futures), use these "
        "futures, not ETF proxies**, with the paper's markets that are in this list (name the missing ones in the "
        "deviations). A universe is either all futures or none, daily rebalancing only (`D`, `W` or `M`, no intraday). "
        "Trades pay half the market's bid-ask spread plus commission, and each roll to the next contract trades the "
        "position twice. Contracts are large (one E-mini S&P 500 is about $300k), so add a deviation saying a "
        "small account cannot hold the exact weights.\n")


def paper_header(cand: dict) -> str:
    """Bibliographic facts from discovery (arXiv / OpenAlex metadata)."""
    rows = [("Title", cand.get("title")), ("Authors", ", ".join(cand.get("authors") or [])),
            ("Year (first public version or publication)", cand.get("year")),
            ("Published / submitted", cand.get("published")), ("Journal or venue", cand.get("journal")),
            ("DOI", cand.get("doi")), ("arXiv id", cand.get("arxiv_id")),
            ("Landing page URL (use as paper.url)", cand.get("url"))]
    return "\n".join(f"- {k}: {v}" for k, v in rows if v)


def user_prompt(cand: dict, text: str | None, text_source: str, siblings: list[str] = (),
                current: str | None = None) -> str:
    """The paper itself: metadata, abstract and (if available) the full text. ``current``: the library entry
    that is being rewritten ("name: summary"); ``siblings``: the paper's other entries."""
    parts = ["# Paper", paper_header(cand), "", "# Abstract", cand.get("abstract") or "(none)", ""]
    if text:
        cut = text[:settings.MAX_PAPER_CHARS]
        note = "" if len(cut) == len(text) else f" (first {len(cut):,} of {len(text):,} characters)"
        parts += [f"# Full text, from {text_source}{note}", "<paper>", cut, "</paper>", ""]
    else:
        parts += ["# Full text", f"Not available ({text_source}). Work from the abstract and the metadata: derive "
                  "the most faithful implementable version of the rule it describes, fill every unstated detail "
                  "with the most standard choice, and record each assumption (see 'Your decision').", ""]
    if cand.get("variant") and cand.get("entry"):
        parts += ["# Which strategy to implement",
                  "Another entry covers this paper's main strategy. This one was described from the abstract alone, "
                  f"before the paper could be read: {cand['variant']}", "Now find it in the paper and describe the "
                  "authors' own version of it, whatever the sentence above says about the details. If the paper has no such "
                  "strategy, choose reject and say so in the reason. Leave other_strategies empty.", ""]
    elif cand.get("variant"):
        parts += ["# Which strategy to implement",
                  "This paper contains several strategies; another entry covers its main one. Implement only this "
                  f"one: {cand['variant']}", "Give it its own descriptive name and id, and leave other_strategies "
                  "empty. Extra entries exist to add uncorrelated returns: keep this one distinct from the main "
                  "entry (its own signal, instruments or horizon). If it can only be built as a near-copy of the "
                  "main entry (the same signal on the same instrument with other parameters), choose reject and "
                  "say so in the reason.", ""]
    elif current:
        parts += ["# Which strategy to implement",
                  "The library's entry for this paper's main strategy was written from the abstract alone, before "
                  f"the paper could be read: {current}", "Write that entry again from the whole paper: the authors' "
                  "own main strategy, on every market they trade it on that our data covers. Correct whatever the "
                  "sentence above has wrong.", ""]
    if siblings:
        main = bool(current) and not cand.get("variant")
        parts += ["# Already in the library from this paper",
                  ("These side strategies have their own entries. Leave them out of other_strategies, but never leave "
                   "a part of the main strategy out because one of them covers it too:") if main else
                  "Do not describe these again, here or in other_strategies:", *[f"- {x}" for x in siblings], ""]
    if cand.get("classic") and not text:
        parts += ["# A classic paper",
                  "This is a well-known paper published before 2010 (it may come with little or no text). Use what "
                  "is widely documented about its main strategy to fill gaps, record every assumption, and prefer "
                  "the version that can be traded today with the available data (an index universe, ETFs or "
                  "futures as proxies) over rejecting it."
                  + (f" Known as: {cand['classic_note']}." if cand.get("classic_note") else ""), ""]
    parts.append("Answer in the format described in the instructions.")
    return "\n".join(parts)


#: Doubts of the program, not of the reader: the paper may hold the strategy, so it is tried once more.
UNTRACED = "Not every rule could be traced to a passage of the paper"
#: First deviation of a strategy built on a pattern (replication.from_pattern).
OUR_RULE = "The paper measures this pattern but tests no trade on it: the trading rule is ours"
UNCORRECTED = "A second reading of the paper found differences that are not corrected here"


def _doubt(meta: dict, why: str) -> None:
    meta["replication"]["confidence"] = "low"
    meta["replication"]["deviations"].append(why)


def repair_prompt(cand: dict, previous: str, problems: list[str], paper: str | None = None) -> str:
    """Ask for a corrected answer. Stateless: the previous answer is repeated, with the abstract or, when
    the problem is what the paper says, with the whole ``paper`` (the first prompt)."""
    return "\n".join([
        *([paper] if paper else ["# Paper", paper_header(cand), "", "# Abstract", cand.get("abstract") or "(none)"]), "",
        "# Your previous answer", previous.strip(), "",
        "# Problems found by the checks",
        *[f"- {p}" for p in problems], "",
        "Fix every problem and reply with the complete corrected answer in the same format "
        "(one ```json block). If the problems show the strategy cannot use free data with enough "
        "history, change the decision to not_replicable.",
    ])


# --------------------------------------------------------------------------- #
# normalisation and checks
# --------------------------------------------------------------------------- #
def slug(text: str) -> str:
    """Lowercase ASCII words joined by single hyphens."""
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return re.sub(r"-+", "-", s)


def unique_id(sid: str, taken: set[str]) -> str:
    """``sid``, or ``sid-2``, ``sid-3``... if already taken."""
    if sid not in taken:
        return sid
    n = 2
    while f"{sid}-{n}" in taken:
        n += 1
    return f"{sid}-{n}"


def normalise(env: dict, cand: dict, today: date, taken: set[str]) -> dict:
    """The meta.json draft with every field the AI must not decide forced to its value."""
    schema = _schema()
    props = schema["properties"]
    paper_props = props["paper"]["properties"]
    decision = env.get("decision")
    meta = {k: v for k, v in dict(env.get("meta") or {}).items() if k in props}

    names = cand.get("authors") or []
    first_author = names[0].split()[-1] if names and names[0].split() else "unknown"
    sid = slug(meta.get("id") or "")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", sid or "-"):
        sid = slug(f"strategy-{first_author}-{cand.get('year') or today.year}")
    meta["id"] = unique_id(sid, taken)
    meta["status"] = "not_replicable" if decision == "not_replicable" else "active"
    meta["origin"] = "ai-generated"
    meta["verified"] = False
    meta["is_benchmark"] = False
    meta["added"] = today.isoformat()
    meta["cost_bps"] = None
    if meta["status"] == "active":
        meta["status_reason"] = None
        seen: list[str] = []
        for t in meta.get("instruments") or []:
            t = str(t).strip().upper()
            if t and t not in seen:
                seen.append(t)
        meta["instruments"] = seen
    else:
        meta["instruments"] = []
        meta["status_reason"] = (meta.get("status_reason") or env.get("reason") or "").strip() or None

    paper = {k: v for k, v in dict(meta.get("paper") or {}).items() if k in paper_props}
    paper["title"] = cand.get("title") or paper.get("title")
    if cand.get("authors"):
        paper["authors"] = list(cand["authors"])
    # paper.year sets the in-sample / out-of-sample split (engine.metrics.publication_cutoff), so it
    # may never be earlier than the discovery record's year: that would count data the authors could
    # have seen as out of sample. A later year (journal publication after an arXiv preprint) is fine.
    year, cand_year = paper.get("year"), cand.get("year")
    if not isinstance(year, int) or not 1950 <= year <= today.year:
        paper["year"] = cand_year
    elif isinstance(cand_year, int) and year < cand_year:
        paper["year"] = cand_year
    for k in ("doi", "arxiv_id"):
        if cand.get(k):
            paper[k] = cand[k]
        paper.setdefault(k, None)
    paper["url"] = cand.get("url") or paper.get("url")
    paper.setdefault("journal", cand.get("journal"))
    paper["citation_verified"] = False
    paper["reported"] = reported_block(env.get("reported"))
    paper.pop("noted", None)
    if noted := noted_block(env.get("reported")):
        paper["noted"] = noted
    meta["paper"] = paper
    if rep := meta.get("replication") or {}:
        rep.pop("compared", None)                              # the pipeline's own note, never the AI's
        if decision == "replicate" and rep.get("from_pattern") is True:
            rep["confidence"] = "low"
            if isinstance(rep.get("deviations"), list) and OUR_RULE not in rep["deviations"]:
                rep["deviations"].insert(0, OUR_RULE)
        else:
            rep.pop("from_pattern", None)
    meta.setdefault("tags", [])
    return meta


def reported_block(found: dict | None) -> dict:
    """meta.paper.reported: all null unless ALLOW_AI_REPORTED_STATS (then labelled as AI-extracted)."""
    empty = {"sharpe": None, "annual_return": None, "annual_vol": None, "source_note": None}
    if not settings.ALLOW_AI_REPORTED_STATS or not isinstance(found, dict) or not found.get("source_note"):
        return empty
    out = {k: (found.get(k) if isinstance(found.get(k), (int, float)) else None) for k in ("sharpe", "annual_return", "annual_vol")}
    if all(v is None for v in out.values()):
        return empty
    return out | {"source_note": AI_NOTE + str(found["source_note"])}


def noted_block(found: dict | None) -> dict | None:
    """meta.paper.noted: the figures the AI found, which the site shows as "not checked" (never as
    verified: those go in ``reported`` once a person has checked them)."""
    if not isinstance(found, dict) or not str(found.get("source_note") or "").strip():
        return None
    out = {k: found[k] if isinstance(found.get(k), (int, float)) and not isinstance(found.get(k), bool) else None
           for k in ("sharpe", "annual_return", "annual_vol")}
    return out | {"source_note": str(found["source_note"]).strip()} if any(v is not None for v in out.values()) else None


def schema_problems(meta: dict) -> list[str]:
    """Problems reported by engine.validate.check_meta_schema (the same check run.py uses)."""
    entry = StrategyEntry(id=meta.get("id", ""), dir=Path("."), meta=meta, meta_error=None, code=None,
                          code_path=Path("strategy.py"), code_hash=None)
    chk = check_meta_schema(entry)
    return [] if chk["passed"] else [f"meta.json schema: {chk['detail']}"]


def semantic_problems(meta: dict) -> list[str]:
    """Checks the schema cannot express."""
    out = []
    if meta["status"] == "active":
        ins = meta.get("instruments") or []
        if not ins:
            out.append("instruments is empty; an active strategy must list the Yahoo tickers it uses")
        if not (meta.get("replication") or {}).get("free_data", False):
            out.append("replication.free_data must be true for an active strategy")
        try:
            name = cal.calendar_of(ins)
        except ValueError as exc:
            out.append(f"instruments: {exc}")
            name = None
        crypto = name == cal.CRYPTO
        if crypto and meta.get("rebalance") == "I":
            other = [t for t in ins if t not in config.CRYPTO_INTRADAY_TICKERS]
            if other:
                out.append(f"intraday crypto has 1-minute data only for {', '.join(config.CRYPTO_INTRADAY_TICKERS)}; "
                           f"not {other} (use daily rebalancing for other coins)")
        if name == cal.FOREX:
            bad = [t for t in ins if t not in config.FOREX_PAIRS]
            if bad:
                out.append(f"unsupported currency pairs {bad}: write pairs as BASE_QUOTE from "
                           f"{', '.join(config.FOREX_CURRENCIES)} in market order (EUR_USD, USD_JPY, EUR_GBP, ...)")
            if meta.get("rebalance") == "I":     # Dukascopy refuses requests, FXCM's archive misses months (2026-12-25)
                out.append("intraday forex is not available (no free source has complete 1-minute currency prices): "
                           "use daily rebalancing if the paper's rule works on daily rates, else not_replicable")
        if name == cal.FUTURES:
            from engine import futures
            for t in ins:
                try:
                    futures.parse_ticker(t)
                except futures.FuturesError as exc:
                    out.append(str(exc))
            if meta.get("rebalance") == "I":
                out.append("futures work with daily rebalancing (D, W or M) only")
        indexes = [t for t in ins if t in config.UNIVERSES]
        if len(indexes) > 1:
            out.append(f"use one index universe, not {indexes}")
        if indexes and meta.get("rebalance") == "I":
            out.append(f"index universe {indexes[0]} works with daily rebalancing (D, W or M) only")
    if not meta.get("rules"):
        out.append("rules is empty")
    return out


def latest_first_price(today) -> str:
    """Latest first-price date an instrument may have: a late start must still leave
    config.MIN_BACKTEST_YEARS after up to settings.LATE_START_WARMUP_YEARS of warm-up."""
    import pandas as pd

    years = config.MIN_BACKTEST_YEARS + settings.LATE_START_WARMUP_YEARS
    return f"{pd.Timestamp(today) - pd.DateOffset(years=years):%Y-%m-%d}"


def check_tickers(tickers: list[str]) -> list[str]:
    """Each ticker downloads (Yahoo; currency pairs from the ECB), is priced from latest_first_price()
    or earlier (a younger one would leave too short a backtest) and is still trading. Index universe
    names ("SP500") are not tickers and are skipped here (engine/universe.py loads them)."""
    import pandas as pd

    from engine import data, futures

    end = cal.last_completed_session()
    need_from = latest_first_price(end)
    problems = []
    for t in tickers:
        if t in config.UNIVERSES:
            continue
        crypto = cal.is_crypto(t)
        where = "Yahoo Finance"
        if cal.is_forex(t):
            if t not in config.FOREX_PAIRS:
                problems.append(f"{t}: not a supported currency pair (two of {', '.join(config.FOREX_CURRENCIES)}, "
                                "market order, e.g. EUR_USD, USD_JPY)")
                continue
            where = "the ECB reference rates"
        if cal.is_future(t):
            try:
                futures.parse_ticker(t)
            except futures.FuturesError as exc:
                problems.append(str(exc))
                continue
            if not futures.available():
                problems.append(f"{t}: futures data is not available on this machine; use ETF proxies instead")
                continue
            try:   # read straight from the data vault, never cached in data/cache
                s = futures.vault_close(t, pd.Timestamp(config.DATA_START)).dropna()
                s = s[s.index <= end]
            except Exception as exc:
                problems.append(f"{t}: no futures data ({type(exc).__name__}: {exc})")
                continue
            if s.empty or s.index[0] > pd.Timestamp(need_from):
                problems.append(f"{t}: futures prices start {s.index[0]:%Y-%m-%d}; they are needed from {need_from}"
                                if len(s) else f"{t}: no futures prices")
            elif (min(end, futures.last_date() or end) - s.index[-1]).days > 15:   # the vault may lag (top-up off)
                problems.append(f"{t}: last futures price {s.index[-1]:%Y-%m-%d}; this market is no longer in the "
                                "data (the CME softs look-alikes stopped trading), use another market")
            continue
        try:
            s = data.daily_closes(t, end).dropna()
        except Exception as exc:
            problems.append(f"{t}: no price data on {where} ({type(exc).__name__}); use a ticker that exists")
            continue
        if s.empty:
            problems.append(f"{t}: no prices on {where}")
        elif s.index[0] > pd.Timestamp(need_from):
            problems.append(f"{t}: prices start {s.index[0]:%Y-%m-%d}, but the backtest needs "
                            f"{config.MIN_BACKTEST_YEARS} years after the warm-up, so they are needed from "
                            f"{need_from}; " + ("use a coin with older history" if crypto else "use an older proxy"))
        elif (end - s.index[-1]).days > 15:
            problems.append(f"{t}: last price {s.index[-1]:%Y-%m-%d}; it seems delisted, use a live ticker")
    return problems


def evidence_of(env: dict, text: str | None) -> tuple[list[str], list[str]]:
    """(for each rule, where it comes from; what is wrong). With the paper's text at hand every rule needs a
    passage that is really in it, or must be called our own choice. The passages themselves are not kept."""
    if not text:
        return [], []
    given = {e.get("rule"): e for e in env.get("evidence") or [] if isinstance(e, dict)}
    notes, problems = [], []
    for i in range(1, len((env.get("meta") or {}).get("rules") or []) + 1):
        e = given.get(i, {})
        quote, where, own = (str(e.get(k) or "").strip() for k in ("quote", "where", "own_choice"))
        if quote and len(quote.split()) >= 4 and texts.contains(text, quote):
            notes.append(f"found in the paper ({where or 'place not given'})" + (f"; our own choice: {own}" if own else ""))
        elif quote:
            notes.append("NOT found in the paper")
            problems.append(f"evidence for rule {i}: these words are not in the paper: {quote[:160]!r}. Copy 5 to 15 "
                            "consecutive words exactly from the passage that states the rule, or correct the rule to "
                            "what the paper says, or give own_choice if the paper does not state it")
        elif own:
            notes.append(f"our own choice: {own}")
        else:
            notes.append("no source given")
            problems.append(f"evidence for rule {i} is missing: give a quote from the paper, or own_choice")
    return notes, problems


def variants_of(env: dict) -> list[dict]:
    """Well-formed ``other_strategies`` entries ({name, description}), at most MAX_VARIANTS_PER_PAPER."""
    out = []
    for v in env.get("other_strategies") or []:
        if isinstance(v, dict) and str(v.get("name") or "").strip() and str(v.get("description") or "").strip():
            out.append({"name": str(v["name"]).strip()[:120], "description": str(v["description"]).strip()[:600]})
    return out[:settings.MAX_VARIANTS_PER_PAPER]


# --------------------------------------------------------------------------- #
# the stage
# --------------------------------------------------------------------------- #
def run(cand: dict, llm: LLM, text: str | None, text_source: str, today: date, taken: set[str],
        tickers: TickerCheck = check_tickers, rounds: int = settings.META_REPAIR_ROUNDS,
        siblings: list[str] = (), current: str | None = None, check_llm: LLM | None = None) -> ExtractResult:
    """Ask Claude for the meta.json draft, check it, repair it up to ``rounds`` times.

    A valid draft is compared with the paper by a second reader (``check_llm``); what they find goes back with
    the paper for a correction. They then grade the corrected rules, and that grade counts, not the writer's
    own. Rules that could still be a better copy are corrected once more; one that fails again is graded low."""
    system = system_prompt(today)
    prompt = user_prompt(cand, text, text_source, siblings, current)
    text = text[:settings.MAX_PAPER_CHARS] if text else None
    answer, problems, reread = "", [], False
    first: ExtractResult | None = None       # the draft the second reader saw
    graded = False                           # the second reader has graded a corrected draft
    for attempt in range(1, rounds + 2):
        answer = llm(system, prompt if attempt == 1 else repair_prompt(cand, answer, problems, prompt if reread else None))
        reread = False
        try:
            env = extract_json(answer)
        except ParseError as exc:
            problems = [f"{exc}. Reply with one ```json block holding the answer object."]
            continue
        decision = env.get("decision")
        if decision not in DECISIONS:
            problems = [f"decision must be one of {', '.join(DECISIONS)}, got {decision!r}"]
            continue
        reason = str(env.get("reason") or "").strip()
        if decision == "reject":
            return ExtractResult("reject", None, reason or "not a trading strategy", attempts=attempt)
        if not isinstance(env.get("meta"), dict):
            problems = ["meta must be the complete meta.json object"]
            continue
        meta = normalise(env, cand, today, taken)
        problems = schema_problems(meta) + semantic_problems(meta)
        if not problems and meta["status"] == "active":
            problems = tickers(meta["instruments"])
        evidence, unfounded = evidence_of(env, text) if meta["status"] == "active" else ([], [])
        if unfounded and attempt == 1:      # one more look at the paper (it is long, so only one)
            problems, reread = problems + unfounded, True
        if not problems:
            if unfounded:           # still not in the paper: say so where the reader looks
                _doubt(meta, UNTRACED)
            result = ExtractResult(decision, meta, reason, str(env.get("notes_for_coder") or "").strip(),
                                   env.get("reported") if isinstance(env.get("reported"), dict) else None,
                                   attempt, variants=[] if cand.get("variant") else variants_of(env), evidence=evidence,
                                   mistakes=first.mistakes if first else [])
            if not (check_llm and text and meta["status"] == "active"):
                return result
            if first:
                if not meta["replication"].get("from_pattern"):       # that rule is ours, and always graded low
                    grade, why = audit.run(cand, meta, text, check_llm)
                    if grade == "rewrite" and not graded and attempt <= rounds:
                        graded, reread = True, True
                        problems = [f"A second reader of the paper says the corrected rules are still not the authors' own: {why} "
                                    "Look it up in the paper and correct the rules, the evidence and the deviations"]
                        continue
                    if grade == "rewrite":
                        _doubt(meta, UNCORRECTED)
                    else:
                        meta["replication"]["confidence"] = audit.CONFIDENCE[grade]
                        if grade == "loose":
                            meta["replication"]["deviations"].append(why or "The paper allows no faithful copy with our data")
                return result
            result.mistakes = check.run(cand, meta, text, check_llm)
            if not result.mistakes:
                return result
            first, reread = result, True
            problems = [f"A second reader of the paper says: {m}. Look it up in the paper. If they are right, correct "
                        "the rules, the evidence and the deviations; if not, leave the rule as it is"
                        for m in result.mistakes]
    if first:                       # the correction never became valid: the first draft, with its doubts in the open
        _doubt(first.meta, UNCORRECTED)
        return first
    return ExtractResult(None, None, "meta.json draft still invalid after repairs", attempts=rounds + 1,
                         problems=problems)
