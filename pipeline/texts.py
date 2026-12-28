"""Find a free, legal copy of a paper's full text (no AI): ``python -m pipeline texts``.

A strategy is only as good as the rules it is written from, and those are in the paper, not in its
abstract. Journals mostly sell the paper, but the authors' own version is often free elsewhere: on
arXiv, at a university, a central bank or a working-paper series. For each paper this looks, in order, at

1. arXiv and the PDF link discovery stored;
2. every free location OpenAlex knows, and the open copy Semantic Scholar knows;
3. other versions under the same title (arXiv, OpenAlex) and the Internet Archive's scholarly
   catalogue, also for a free PDF whose own link is dead.

A copy counts only if it is this paper (:func:`is_paper`: its title and an author at the top). The
result, found or not, is one line in ``pipeline/queue/texts.jsonl``: where the copy is, never the text
itself (CLAUDE.md rule 5). A paper without a copy is looked up again after settings.TEXT_RETRY_DAYS.
SSRN is never opened, a site that refuses a download is left at that (its files are not fetched from an
archive instead), and nothing personal is sent to any site.
"""
from __future__ import annotations

import json
import re
import threading
import time
import unicodedata
import urllib.parse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from difflib import SequenceMatcher
from functools import partial
from typing import Callable, Iterable

from pipeline import discover, settings
from pipeline.fulltext import Fetch, html_to_text, pdf_to_text, shorten
from pipeline.store import (HttpError, Paths, append_jsonl, http_get, norm_arxiv, norm_doi, norm_title,
                            read_jsonl)

Log = Callable[[str], None]
Links = dict[str, list[str]]           # {paper key: links to try, best first}

BATCH = 50                 # papers looked up at a time (OpenAlex takes 50 ids in one request)
WORKERS = 16               # downloads at the same time, never two from one site
MAX_DOWNLOADS = 14         # per paper and round
PAUSE_S = 1.0              # between two requests to one site
HOST_REFUSALS = 6          # a site that refuses this often in a row is left alone for the rest of the run
DEAD = ("HTTP 404", "HTTP 410", "failed", "timed out", "CERTIFICATE")    # the link no longer works
MIN_HTML_CHARS = 20_000    # a web page shorter than this is a landing page, not the paper
#: Never opened: SSRN (rule 5), sites that forbid automatic downloads, and pirate copies.
SKIP_HOSTS = ("ssrn.com", "researchgate.net", "academia.edu", "sci-hub", "libgen", "scribd.com", "jstor.org")
S2_BATCH = "https://api.semanticscholar.org/graph/v1/paper/batch?fields=title,openAccessPdf,externalIds"
FATCAT = "https://api.fatcat.wiki/v0/release/lookup"
WAYBACK = "https://web.archive.org/web/2id_/"


def paper_key(cand: dict) -> str:
    """The paper's key: the strategies found in one paper share its text."""
    return cand.get("parent_key") or cand["key"]


def known(paths: Paths) -> dict[str, dict]:
    """{paper key: its latest record in texts.jsonl}."""
    return {r["key"]: r for r in read_jsonl(paths.texts)}


def has_text(rec: dict | None) -> bool:
    return bool(rec and rec.get("url"))


def is_missing(rec: dict | None, today: date) -> bool:
    """Was the paper looked up lately without finding a copy? (Later it is worth another look.)"""
    return bool(rec and not rec.get("url")
                and str(rec.get("date")) > (today - timedelta(days=settings.TEXT_RETRY_DAYS)).isoformat())


# --------------------------------------------------------------------------- #
# is it the right paper?
# --------------------------------------------------------------------------- #
def _compact(text: str) -> str:
    """Lowercase letters and digits only, so line breaks and odd spacing in a PDF do not matter."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "", text)


def contains(text: str, quote: str) -> bool:
    """Does ``text`` hold ``quote``, spacing, hyphens and punctuation aside?"""
    return bool(_compact(quote)) and _compact(quote) in _compact(text)


def _surnames(authors: Iterable[str]) -> set[str]:
    return {s for a in authors or [] if (s := _compact(str(a).split(",")[0].split()[-1] if str(a).strip() else ""))
            and len(s) > 1}


def is_paper(text: str, cand: dict) -> bool:
    """Is this the paper? Most words of its title, and an author, stand on the first pages."""
    head = _compact(text[:5000])
    words = [w for w in (norm_title(cand.get("title")) or "").split() if len(w) > 3]
    names = _surnames(cand.get("authors"))
    return (bool(words) and sum(w in head for w in words) >= 0.75 * len(words)
            and (not names or any(n in head for n in names)))


def same_paper(title: str | None, authors: Iterable[str], cand: dict) -> bool:
    """Is a search result a version of this paper: nearly the same title, and an author in common?"""
    a, b = norm_title(title) or "", norm_title(cand.get("title")) or ""
    names = _surnames(cand.get("authors"))
    return (bool(a and b) and SequenceMatcher(None, a, b).ratio() >= 0.85
            and (not names or bool(names & _surnames(authors))))


# --------------------------------------------------------------------------- #
# where copies may be
# --------------------------------------------------------------------------- #
def _arxiv_links(arxiv_id: str | None) -> list[str]:
    aid = norm_arxiv(arxiv_id)
    return [f"https://arxiv.org/html/{aid}", f"https://arxiv.org/pdf/{aid}"] if aid else []


def _work_links(work: dict) -> list[str]:
    """Links of one OpenAlex work: PDFs first, then the pages of free locations."""
    places = [p for p in work.get("locations") or [] if p]
    pages = [p.get("landing_page_url") or "" for p in places if p.get("is_oa")]
    arxiv = [x for p in places if "arxiv.org/" in (u := p.get("landing_page_url") or "") for x in _arxiv_links(u)]
    return arxiv + [p["pdf_url"] for p in places if p.get("is_oa") and p.get("pdf_url")] + [u for u in pages if u]


def _openalex(params: dict, fetch: Fetch) -> list[dict]:
    if settings.OPENALEX_API_KEY:
        params = params | {"api_key": settings.OPENALEX_API_KEY}
    return json.loads(fetch(f"{settings.OPENALEX_API}?{urllib.parse.urlencode(params)}")).get("results") or []


OPENALEX_SELECT = "id,doi,display_name,authorships,locations"


def from_openalex(papers: list[dict], fetch: Fetch) -> Links:
    """Every free location of each paper's OpenAlex record, by OpenAlex id or DOI."""
    out: Links = {}
    for field, own in (("openalex_id", lambda c: c.get("openalex_id")),
                       ("doi", lambda c: None if c.get("openalex_id") else norm_doi(c.get("doi")))):
        ids = {own(c): paper_key(c) for c in papers if own(c) and not re.search(r"[|,\s]", own(c))}
        if not ids:
            continue
        works = _openalex({"filter": f"{'openalex' if field == 'openalex_id' else 'doi'}:{'|'.join(ids)}",
                           "per-page": 100, "select": OPENALEX_SELECT}, fetch)
        for w in works:
            wid = (w.get("id") or "").rsplit("/", 1)[-1] if field == "openalex_id" else norm_doi(w.get("doi"))
            if wid in ids:
                out[ids[wid]] = _work_links(w)
    return out


def from_semantic_scholar(papers: list[dict], post: Callable[[str, bytes], bytes]) -> Links:
    """Semantic Scholar's open copy, and the arXiv version it links to the journal's."""
    ids = {paper_key(c): f"DOI:{norm_doi(c['doi'])}" for c in papers if c.get("doi")}
    if not ids:
        return {}
    found = json.loads(post(S2_BATCH, json.dumps({"ids": list(ids.values())}).encode()))
    out: Links = {}
    for key, p in zip(ids, found):
        if p:
            pdf = (p.get("openAccessPdf") or {}).get("url")
            out[key] = _arxiv_links((p.get("externalIds") or {}).get("ArXiv")) + ([pdf] if pdf else [])
    return out


def from_arxiv_titles(papers: list[dict], fetch: Fetch) -> Links:
    """The same paper on arXiv, by title."""
    out: Links = {}
    titled = [c for c in papers if len(norm_title(c.get("title")) or "") >= 12]
    for i in range(0, len(titled), 10):
        some = titled[i:i + 10]
        query = " OR ".join(f'ti:"{norm_title(c["title"])}"' for c in some)
        recs = discover.parse_arxiv(fetch(f"{settings.ARXIV_API}?" + urllib.parse.urlencode(
            {"search_query": query, "max_results": 50})))
        for c in some:
            for r in recs:
                if same_paper(r["title"], r["authors"], c):
                    out.setdefault(paper_key(c), []).extend(_arxiv_links(r.get("arxiv_id")))
    return out


def from_openalex_titles(cand: dict, fetch: Fetch) -> list[str]:
    """Other versions (working papers, theses) that OpenAlex keeps as separate records."""
    title = norm_title(cand.get("title")) or ""
    if len(title) < 12:
        return []
    works = _openalex({"filter": f"title.search:{title}", "per-page": 10, "select": OPENALEX_SELECT}, fetch)
    return [u for w in works
            if same_paper(w.get("display_name"), [(a.get("author") or {}).get("display_name") or ""
                                                  for a in w.get("authorships") or []], cand)
            for u in _work_links(w)]


def from_internet_archive(cand: dict, fetch: Fetch) -> list[str]:
    """PDFs the Internet Archive collected for the paper's DOI (its open catalogue, fatcat)."""
    doi = norm_doi(cand.get("doi"))
    if not doi:
        return []
    rel = json.loads(fetch(f"{FATCAT}?" + urllib.parse.urlencode(
        {"doi": doi, "expand": "files", "hide": "abstracts,refs"})))
    return [u["url"] for f in rel.get("files") or [] for u in f.get("urls") or [] if u.get("url")]


# --------------------------------------------------------------------------- #
# trying the links
# --------------------------------------------------------------------------- #
class Downloader:
    """``fetch`` for many threads: one download at a time per site, and a site that keeps refusing is
    left alone for the rest of the run."""

    def __init__(self, fetch: Fetch) -> None:
        self.fetch = fetch
        self.locks: dict[str, threading.Lock] = defaultdict(threading.Lock)
        self.refused: Counter = Counter()

    def __call__(self, url: str) -> bytes:
        host = urllib.parse.urlsplit(url).netloc.lower()
        with self.locks[host]:
            if self.refused[host] >= HOST_REFUSALS:
                raise HttpError("site refuses downloads")
            try:
                data = self.fetch(url)
            except HttpError as exc:
                if "HTTP 404" not in str(exc) and host != "doi.org":     # doi.org only passes on
                    self.refused[host] += 1
                raise
            finally:
                time.sleep(PAUSE_S)
            self.refused[host] = 0
            return data


_META_PDF = re.compile(r"<meta[^>]+citation_pdf_url[^>]*>", re.I)
_CONTENT = re.compile(r"content\s*=\s*[\"']([^\"']+)", re.I)
_HREF = re.compile(r"(?:href|value)\s*=\s*[\"']([^\"']+?\.pdf(?:\?[^\"']*)?|[^\"']*/bitstreams?/[^\"']+)[\"']", re.I)
_ANY_PDF = re.compile(r"https?://[^\s\"'<>;&]+?\.pdf", re.I)


def pdf_links(html: str, url: str) -> list[str]:
    """The PDFs a paper's web page points to, best first."""
    named = [c.group(1) for m in _META_PDF.findall(html) if (c := _CONTENT.search(m))]
    found = named + _HREF.findall(html) + _ANY_PDF.findall(urllib.parse.unquote(html))
    return list(dict.fromkeys(urllib.parse.urljoin(url, u.replace("&amp;", "&")) for u in found))[:5]


def allowed(url: str) -> bool:
    """May ``url`` be opened? Also asked for every redirect: SSRN papers hide behind doi.org/10.2139/..."""
    host = urllib.parse.urlsplit(url).netloc.lower()
    return (url.lower().startswith(("http://", "https://")) and "10.2139/ssrn" not in url.lower()
            and not any(s in host for s in SKIP_HOSTS))


def open_link(url: str, fetch: Fetch) -> tuple[str | None, list[str]]:
    """(the text behind ``url``, further links): a PDF's or a full-text page's text, or a landing page's PDFs."""
    data = fetch(url)
    if data.lstrip()[:5].startswith(b"%PDF"):
        return pdf_to_text(data), []
    html = data.decode("utf-8", "replace")
    text = html_to_text(html)
    whole = len(text) >= MIN_HTML_CHARS and re.search(r"(?i)\bintroduction\b", text) and re.search(r"(?i)\bconclu", text)
    return (text if whole else None), pdf_links(html, url)


def try_links(cand: dict, links: list[str], fetch: Fetch, tried: dict[str, str]) -> tuple[str, str] | None:
    """(link, text) of the first link that holds the paper, or None. ``tried`` collects {link: why not}."""
    queue = [u for u in dict.fromkeys(links) if allowed(u) and u not in tried]
    budget = MAX_DOWNLOADS
    while queue and budget:
        url = queue.pop(0)
        budget -= 1
        try:
            text, more = open_link(url, fetch)
        except HttpError as exc:
            m = re.search(r"HTTP (?:Error )?\d+|refuses|not opened|timed out|CERTIFICATE", str(exc))
            tried[url] = m.group(0) if m else "failed"
            continue
        except Exception as exc:         # a broken page must not stop the others
            tried[url] = type(exc).__name__
            continue
        if text and len(text) >= settings.MIN_TEXT_CHARS:
            if is_paper(text, cand):
                return url, text
            tried[url] = "another paper"
        else:
            tried[url] = "too short or unreadable" if text or not more else "page"
        queue = [u for u in more if allowed(u) and u not in tried and u not in queue] + queue
    return None


def _archived(tried: dict[str, str]) -> list[str]:
    """The Internet Archive's copies of free PDFs whose link is dead. Never of one its site refused."""
    return [WAYBACK + u for u, why in tried.items()
            if why in DEAD and WAYBACK not in u and ("pdf" in u.lower() or "bitstream" in u)]


# --------------------------------------------------------------------------- #
# the search
# --------------------------------------------------------------------------- #
def _polite(url: str) -> bytes:
    return http_get(url, timeout=settings.TEXT_TIMEOUT_S, retries=0, allowed=allowed)


def search(papers: list[dict], today: date, fetch: Fetch = _polite,
           post: Callable[[str, bytes], bytes] | None = None, log: Log = print) -> dict[str, tuple[dict, str | None]]:
    """{paper key: (its texts.jsonl record, its text or None)} for ``papers`` (one candidate per paper)."""
    post = post or (lambda url, data: http_get(url, data=data))
    get = fetch if isinstance(fetch, Downloader) else Downloader(fetch)
    by_key = {paper_key(c): c for c in papers}
    tried: dict[str, dict[str, str]] = {k: {} for k in by_key}
    found: dict[str, tuple[str, str]] = {}
    clock = [time.monotonic()]

    def lap(step: str) -> None:
        now = time.monotonic()
        log(f"  {step}: {len(found)} of {len(by_key)} found, {now - clock[0]:.0f} s")
        clock[0] = now

    def ask(name: str, source: Callable[[], Links | list[str]], empty):
        try:
            return source()
        except Exception as exc:        # one source down must not stop the others
            log(f"  {name}: {type(exc).__name__}: {str(exc)[:160]}")
            return empty

    def attempt(links: Links) -> None:
        todo = [k for k in by_key if k not in found and links.get(k)]
        with ThreadPoolExecutor(WORKERS) as pool:
            for k, hit in zip(todo, pool.map(lambda k: try_links(by_key[k], links[k], get, tried[k]), todo)):
                if hit:
                    found[k] = hit

    alex = ask("openalex", lambda: from_openalex(papers, get), {})
    s2 = ask("semantic scholar", lambda: from_semantic_scholar(papers, post), {})
    attempt({k: _arxiv_links(c.get("arxiv_id")) + [u for u in [c.get("pdf_url")] if u] + alex.get(k, []) + s2.get(k, [])
             for k, c in by_key.items()})
    lap("known places")
    left = [c for k, c in by_key.items() if k not in found]
    axv = ask("arxiv titles", lambda: from_arxiv_titles(left, get), {})
    attempt({paper_key(c): axv.get(paper_key(c), [])
             + ask("openalex titles", partial(from_openalex_titles, c, get), []) for c in left})
    lap("titles")
    left = [c for c in left if paper_key(c) not in found]
    with ThreadPoolExecutor(4) as pool:
        ia = list(pool.map(lambda c: _quiet(lambda: from_internet_archive(c, get)), left))
    attempt({paper_key(c): links + _archived(tried[paper_key(c)]) for c, links in zip(left, ia)})
    lap("Internet Archive")

    out = {}
    for k in by_key:
        rec = {"key": k, "date": today.isoformat(), "url": None, "chars": 0}
        text = None
        if k in found:
            rec["url"], text = found[k]
            rec["chars"] = len(text)
        elif tried[k]:
            rec["tried"] = dict(list(tried[k].items())[:MAX_DOWNLOADS])
        out[k] = (rec, text)
    return out


def _quiet(source: Callable[[], list[str]]) -> list[str]:
    """The links, or none: most DOIs are simply not in the catalogue (404)."""
    try:
        return source()
    except Exception:
        return []


def look(paths: Paths, papers: list[dict], today: date | None = None, max_minutes: float | None = None,
         fetch: Fetch = _polite, post: Callable[[str, bytes], bytes] | None = None, log: Log = print) -> int:
    """Look up every paper that has no record yet (or whose last look is old). Returns how many were found."""
    today = today or date.today()
    have = known(paths)
    todo = list({paper_key(c): c for c in reversed(papers)
                 if not has_text(have.get(paper_key(c))) and not is_missing(have.get(paper_key(c)), today)}.values())[::-1]
    if not todo:
        return 0
    log(f"looking for free copies of {len(todo)} papers")
    get, n, done, started = Downloader(fetch), 0, 0, time.monotonic()
    for i in range(0, len(todo), BATCH):
        if max_minutes is not None and (time.monotonic() - started) / 60 >= max_minutes:
            log("  out of time; the rest is looked up in the next run")
            break
        got = search(todo[i:i + BATCH], today, get, post, log)
        append_jsonl(paths.texts, [rec for rec, _ in got.values()])
        n += sum(has_text(rec) for rec, _ in got.values())
        done += len(got)
        log(f"  {done} looked up, {n} found")
    return n


def read(cand: dict, paths: Paths, today: date | None = None, fetch: Fetch = _polite,
         post: Callable[[str, bytes], bytes] | None = None) -> tuple[str | None, str]:
    """(the paper's full text or None, where it came from). Opens the copy on record, else searches."""
    today = today or date.today()
    key = paper_key(cand)
    rec = known(paths).get(key)
    if has_text(rec):
        hit = try_links(cand, [rec["url"]], fetch, {})
        if hit:
            return shorten(hit[1], f"full text ({hit[0]}), read in memory")
    if is_missing(rec, today):
        return None, "abstract only (no free copy found)"
    paper = dict(cand, key=key)
    rec, text = search([paper], today, fetch, post, lambda m: None)[key]
    append_jsonl(paths.texts, [rec])
    if text is None:
        return None, "abstract only (no free copy found)"
    return shorten(text, f"full text ({rec['url']}), read in memory")


def report(paths: Paths) -> str:
    """How many papers have a free copy, where they came from, and why the others' links failed."""
    recs = known(paths).values()
    hosts = Counter(urllib.parse.urlsplit(r["url"]).netloc for r in recs if has_text(r))
    why = Counter(w for r in recs if not has_text(r) for w in set((r.get("tried") or {"": "no link"}).values()))
    return "\n".join([f"full texts: {sum(hosts.values())} of {len(recs)} papers looked up",
                      "  found at: " + ", ".join(f"{h} {n}" for h, n in hosts.most_common(25)),
                      "  not found: " + ", ".join(f"{w} {n}" for w, n in why.most_common())])
