"""Find a free, legal copy of a paper's full text: ``python -m pipeline texts``.

A strategy is only as good as the rules it is written from, and those are in the paper, not in its
abstract. Journals mostly sell the paper, but the authors' own version is often free elsewhere: on
arXiv, at a university, a central bank or a working-paper series. For each paper this looks, in order, at

1. arXiv and the PDF link discovery stored;
2. every free location OpenAlex knows, and the open copy Semantic Scholar knows;
3. other versions under the same title (arXiv, OpenAlex), OpenAIRE, which ties a journal's DOI to copies in
   other archives (tried 2027-01-02: 4 of about 200 papers still missing), CORE, which lists the
   open archives of universities, and the Internet Archive's scholarly catalogue, also for a free PDF whose own link is dead.

A paper none of them knows is then searched for on the web by Claude (:func:`look_web`, prompts/find.md;
since 2027-01-01): authors often keep a free copy on their own or their employer's site. Claude only
names links; the rest here needs no AI.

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
from html import unescape
from typing import Callable, Iterable

from pipeline import discover, settings
from pipeline.fulltext import Fetch, html_to_text, pdf_to_text, shorten
from pipeline.llm import LLM, LLMError, ParseError, extract_json
from pipeline.store import (HttpError, Paths, append_jsonl, http_get, norm_arxiv, norm_doi, norm_title,
                            read_jsonl)

Log = Callable[[str], None]
Links = dict[str, list[str]]           # {paper key: links to try, best first}

BATCH = 50                 # papers looked up at a time (OpenAlex takes 50 ids in one request)
WORKERS = 16               # downloads at the same time, never two from one site
WEB_WORKERS = 8            # web searches by Claude at the same time
MAX_DOWNLOADS = 14         # per paper and round
PAUSE_S = 1.0              # between two requests to one site
ARXIV_API_PAUSE_S = 3.0    # what arXiv asks for
CORE_PAUSE_S = 15.0        # CORE answers 100 questions a day without a key, at most 10 a minute
CORE_WAIT_S = 60.0         # after it says "too many", before asking once more
OPENAIRE_DOIS = 10         # DOIs in one question to OpenAIRE, its limit; it answers 60 questions an hour
CORE_TITLES = 10           # titles in one question to CORE: it answers with at most 100 copies
HOST_REFUSALS = 6          # a site that refuses this often in a row is left alone for the rest of the run
PASS_ON = ("doi.org", "hdl.handle.net")      # they only pass on to another site, so a refusal is never theirs
DEAD = ("HTTP 404", "HTTP 410", "failed", "timed out", "CERTIFICATE")    # the link no longer works
MIN_HTML_CHARS = 20_000    # a web page shorter than this is a landing page, not the paper
#: Never opened: SSRN (rule 5), sites that forbid automatic downloads, and pirate copies.
SKIP_HOSTS = ("ssrn.com", "researchgate.net", "academia.edu", "sci-hub", "libgen", "scribd.com", "jstor.org",
              "core.ac.uk")     # its API answers programs, its website does not
#: Asked in this order. "own link": the arXiv id and PDF link discovery stored.
SOURCES = ("own link", "openalex", "semantic scholar", "arxiv", "openalex titles", "openaire", "core", "internet archive")
#: A source added later: a paper without a copy whose last look was before this day still has to be asked there.
ADDED = {"core": "2027-01-02", "openaire": "2027-01-03"}
S2_BATCH = "https://api.semanticscholar.org/graph/v1/paper/batch?fields=title,openAccessPdf,externalIds"
CORE = "https://api.core.ac.uk/v3/search/outputs/"
OPENAIRE = "https://api.openaire.eu/graph/v2/researchProducts"
FATCAT = "https://api.fatcat.wiki/v0/release/lookup"
WAYBACK = "https://web.archive.org/web/2id_/"


def paper_key(cand: dict) -> str:
    """The paper's key: the strategies found in one paper share its text."""
    return cand.get("parent_key") or cand["key"]


def known(paths: Paths) -> dict[str, dict]:
    """{paper key: its latest record in texts.jsonl}."""
    out: dict[str, dict] = {}
    for r in read_jsonl(paths.texts):
        web = r.get("web") or out.get(r["key"], {}).get("web")      # the last web search outlives later looks
        out[r["key"]] = r | {"web": web} if web else r
    for k, r in out.items():
        new = {s for s, day in ADDED.items() if not r.get("url") and str(r.get("date")) < day}
        if new:
            out[k] = r | {"unasked": sorted(new | set(r.get("unasked") or []))}
    return out


def has_text(rec: dict | None) -> bool:
    return bool(rec and rec.get("url"))


def one_per_paper(papers: Iterable[dict]) -> dict[str, dict]:
    """{paper key: its first candidate}, in the order given: the most wanted papers stay first."""
    out: dict[str, dict] = {}
    for c in papers:
        out.setdefault(paper_key(c), c)
    return out


def is_missing(rec: dict | None, today: date) -> bool:
    """Was the paper looked up lately without finding a copy? It is worth another look later, or the next
    day if a source did not answer (``unasked``)."""
    days = 1 if rec and rec.get("unasked") else settings.TEXT_RETRY_DAYS
    return bool(rec and not rec.get("url") and str(rec.get("date")) > (today - timedelta(days=days)).isoformat())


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


_SUPPLEMENT = re.compile("supplementto|supplementalmaterial|supplementarymaterial|onlineappendix|internetappendix|onlinesupplement|curriculumvitae")


def is_paper(text: str, cand: dict) -> bool:
    """Is this the paper? Most words of its title, and an author, stand on the first pages, and it is not only
    the paper's supplement."""
    head = _compact(text[:5000])
    if _SUPPLEMENT.search(head[:250]):
        return False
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
    try:
        found = json.loads(post(S2_BATCH, json.dumps({"ids": list(ids.values())}).encode()))
    except HttpError as exc:
        if "HTTP 400" in str(exc):      # its answer when it knows none of them
            return {}
        raise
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


def from_openaire(papers: list[dict], fetch: Fetch) -> Links:
    """Every place OpenAIRE, Europe's open catalogue of research, knows for the papers' DOIs (at most
    OPENAIRE_DOIS): it joins the versions of a paper that stand in different archives."""
    by_doi = {doi: paper_key(c) for c in papers if (doi := norm_doi(c.get("doi"))) and "," not in doi}
    if not by_doi:
        return {}
    answer = fetch(f"{OPENAIRE}?" + urllib.parse.urlencode({"pid": ",".join(by_doi), "pageSize": 100}))
    out: Links = {}
    for work in json.loads(answer).get("results") or []:
        places = work.get("instances") or []
        ids = (work.get("pids") or []) + [i for p in places for i in (p.get("pids") or []) + (p.get("alternateIdentifiers") or [])]
        for doi in {norm_doi(str(i.get("value"))) for i in ids} & set(by_doi):
            out.setdefault(by_doi[doi], []).extend(u for p in places for u in p.get("urls") or [])
    return out


def from_core(papers: list[dict], fetch: Fetch) -> Links:
    """Copies in the open archives of universities, which CORE lists, by title (at most CORE_TITLES
    papers). The links are the archives' own: CORE's website refuses programs."""
    titled = [c for c in papers if len(norm_title(c.get("title")) or "") >= 12]
    if not titled:
        return {}
    query = " OR ".join(f'title:"{norm_title(c["title"])}"' for c in titled)
    url = f"{CORE}?" + urllib.parse.urlencode({"q": query, "limit": 100})
    try:
        answer = fetch(url)
    except HttpError as exc:
        if "429" not in str(exc):
            raise
        time.sleep(CORE_WAIT_S)
        answer = fetch(url)
    out: Links = {}
    for w in json.loads(answer).get("results") or []:
        for c in titled:
            if same_paper(w.get("title"), [a.get("name") or "" for a in w.get("authors") or []], c):
                out.setdefault(paper_key(c), []).extend(w.get("sourceFulltextUrls") or [])
    return out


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
                if "HTTP 404" not in str(exc) and host not in PASS_ON:
                    self.refused[host] += 1
                raise
            finally:
                time.sleep({"export.arxiv.org": ARXIV_API_PAUSE_S, "api.core.ac.uk": CORE_PAUSE_S}.get(host, PAUSE_S))
            self.refused[host] = 0
            return data


_META_PDF = re.compile(r"<meta[^>]+citation_pdf_url[^>]*>", re.I)
_CONTENT = re.compile(r"content\s*=\s*[\"']([^\"']+)", re.I)
_HREF = re.compile(r"(?:href|value)\s*=\s*[\"']([^\"']+?\.pdf(?:\?[^\"']*)?|[^\"']*/bitstreams?/[^\"']+)[\"']", re.I)
_ANY_PDF = re.compile(r"https?://[^\s\"'<>;&]+?\.pdf", re.I)


_DSPACE = re.compile(r"(https?://[^/]+)/bitstreams/([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})/download\b.*", re.I)


_OJS_VIEW = re.compile(r"(https?://.+/article)/view/(\d+/\d+)/?", re.I)


def pdf_links(html: str, url: str) -> list[str]:
    """The PDFs a paper's web page at ``url`` points to, best first."""
    named = [c.group(1) for m in _META_PDF.findall(html) if (c := _CONTENT.search(m))]
    found = named + _HREF.findall(html) + _ANY_PDF.findall(urllib.parse.unquote(html))
    if view := _OJS_VIEW.fullmatch(url):           # Open Journal Systems shows the PDF in a viewer
        found.insert(0, f"{view.group(1)}/download/{view.group(2)}")
    links = (urllib.parse.urljoin(url, unescape(unescape(u))) for u in found)       # some escape twice
    # Many universities' archives (DSpace) answer a program's "download" with an empty page; the file is here:
    return list(dict.fromkeys(_DSPACE.sub(r"\1/server/api/core/bitstreams/\2/content", u) for u in links))[:5]


def allowed(url: str) -> bool:
    """May ``url`` be opened? Also asked for every redirect: SSRN papers hide behind doi.org/10.2139/..."""
    host = urllib.parse.urlsplit(url).netloc.lower()
    return (url.lower().startswith(("http://", "https://")) and "10.2139/ssrn" not in url.lower()
            and not any(s in host for s in SKIP_HOSTS)
            and "." in host and not re.fullmatch(r"[\d.]+(:\d+)?|\[.*", host))      # a public name, not a bare address


def open_link(url: str, fetch: Fetch) -> tuple[str | None, list[str]]:
    """(the text behind ``url``, further links): a PDF's or a full-text page's text, or a landing page's PDFs."""
    data = fetch(url)
    if data.lstrip()[:5].startswith(b"%PDF"):
        return pdf_to_text(data), []
    html = data.decode("utf-8", "replace")
    text = html_to_text(html)
    whole = len(text) >= MIN_HTML_CHARS and re.search(r"(?i)\bintroduction\b", text) and re.search(r"(?i)\bconclu", text)
    return (text if whole else None), pdf_links(html, getattr(data, "url", "") or url)


def try_links(cand: dict, links: list[str], fetch: Fetch, tried: dict[str, str]) -> tuple[str, str] | None:
    """(link, text) of the first link that holds the paper, or None. ``tried`` collects {link: why not}."""
    links = [re.sub(r"(?i)^https?://(dx\.)?doi\.org/", "https://doi.org/", u) for u in links]
    links = [_DSPACE.sub(r"\1/server/api/core/bitstreams/\2/content", u) for u in links]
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
           post: Callable[[str, bytes], bytes] | None = None, log: Log = print,
           have: dict[str, dict] | None = None, places: Links | None = None,
           closed: set[str] | None = None) -> dict[str, tuple[dict, str | None]]:
    """{paper key: (its texts.jsonl record, its text or None)} for ``papers`` (one candidate per paper).

    A source that does not answer (OpenAlex has a small free allowance a day) goes into the record's
    ``unasked``, and the next look asks only that (``have``: the records so far). ``places``: what
    OpenAlex said about these papers, if it was asked before. ``closed``: sources whose allowance is
    used up; this adds to it.
    """
    post = post or (lambda url, data: http_get(url, data=data))
    get = fetch if isinstance(fetch, Downloader) else Downloader(fetch)
    closed = set() if closed is None else closed
    by_key = {paper_key(c): c for c in papers}
    wanted = {k: set((have or {}).get(k, {}).get("unasked") or SOURCES) for k in by_key}
    unasked: dict[str, set[str]] = {k: set() for k in by_key}
    tried: dict[str, dict[str, str]] = {k: {} for k in by_key}
    found: dict[str, tuple[str, str]] = {}

    def left(source: str) -> list[dict]:
        return [c for k, c in by_key.items() if k not in found and source in wanted[k]]

    def ask(source: str, some: list[dict], question: Callable[[], Links]) -> Links:
        """The source's links; if it does not answer, ``some`` papers still have to be asked there."""
        if not some:
            return {}
        try:
            if source in closed:
                raise HttpError("allowance used up")
            return question()
        except Exception as exc:        # one source down must not stop the others
            if source not in closed:
                log(f"  {source}: no answer ({type(exc).__name__}: ...{str(exc)[-80:]})")
            if source.startswith(("openalex", "openaire", "core")) and re.search("429|refuses", str(exc)):
                closed.update(x for x in SOURCES if x.startswith(source.split()[0]))
            for c in some:
                unasked[paper_key(c)].add(source)
            return {}

    def attempt(*links: Links) -> None:
        todo = {k: [u for one in links for u in one.get(k, [])] for k in by_key if k not in found}
        todo = {k: v for k, v in todo.items() if v}
        with ThreadPoolExecutor(WORKERS) as pool:
            for k, hit in zip(todo, pool.map(lambda k: try_links(by_key[k], todo[k], get, tried[k]), todo)):
                if hit:
                    found[k] = hit

    own = {paper_key(c): _arxiv_links(c.get("arxiv_id")) + [u for u in [c.get("pdf_url")] if u] for c in left("own link")}
    some = left("openalex")
    if places is None:
        places = ask("openalex", some, lambda: from_openalex(some, get))
    else:
        for c in some:
            if paper_key(c) not in places:
                unasked[paper_key(c)].add("openalex")
    s2 = left("semantic scholar")
    attempt(own, places, ask("semantic scholar", s2, lambda: from_semantic_scholar(s2, post)))
    axv = left("arxiv")
    attempt(ask("arxiv", axv, lambda: from_arxiv_titles(axv, get)))
    titles: Links = {}
    for c in left("openalex titles"):
        titles |= ask("openalex titles", [c], lambda: {paper_key(c): from_openalex_titles(c, get)})
    attempt(titles)
    for source, size, question in (("openaire", OPENAIRE_DOIS, from_openaire), ("core", CORE_TITLES, from_core)):
        copies: Links = {}
        waiting = left(source)
        for i in range(0, len(waiting), size):
            some = waiting[i:i + size]
            copies |= ask(source, some, lambda: question(some, get))
        attempt(copies)
    archive = left("internet archive")
    with ThreadPoolExecutor(4) as pool:
        ia = dict(zip(map(paper_key, archive), pool.map(lambda c: _quiet(lambda: from_internet_archive(c, get)), archive)))
    attempt(ia, {k: _archived(tried[k]) for k in by_key})

    out = {}
    for k in by_key:
        rec = {"key": k, "date": today.isoformat(), "url": None, "chars": 0}
        text = None
        if k in found:
            rec["url"], text = found[k]
            rec["chars"] = len(text)
        else:
            if tried[k]:
                rec["tried"] = dict(list(tried[k].items())[:MAX_DOWNLOADS])
            if unasked[k]:
                rec["unasked"] = sorted(unasked[k])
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
    todo = [c for k, c in one_per_paper(papers).items() if not has_text(have.get(k)) and not is_missing(have.get(k), today)]
    # papers never looked up before those with only a silent source left to ask
    todo.sort(key=lambda c: paper_key(c) in have and bool(have[paper_key(c)].get("unasked")))
    if not todo:
        return 0
    log(f"looking for free copies of {len(todo)} papers")
    get, closed, n, done, started = Downloader(fetch), set(), 0, 0, time.monotonic()
    places = _all_places([c for c in todo if "openalex" in (have.get(paper_key(c), {}).get("unasked") or SOURCES)],
                         get, closed, log)
    for i in range(0, len(todo), BATCH):
        if max_minutes is not None and (time.monotonic() - started) / 60 >= max_minutes:
            log("  out of time; the rest is looked up in the next run")
            break
        # nothing to ask but a source whose allowance is used up: it keeps its record for tomorrow
        some = [c for c in todo[i:i + BATCH] if paper_key(c) in places
                or not set(have.get(paper_key(c), {}).get("unasked") or SOURCES) <= closed]
        if not some:
            continue
        got = search(some, today, get, post, log, have, places, closed)
        append_jsonl(paths.texts, [rec for rec, _ in got.values()])
        n += sum(has_text(rec) for rec, _ in got.values())
        done += len(got)
        log(f"  {done} looked up, {n} found, {(time.monotonic() - started) / 60:.0f} min")
    return n


def web_links(cand: dict, llm: LLM) -> list[str]:
    """Where a web search finds free copies (Claude, prompts/find.md). Nothing is known to be true yet."""
    prompt = "\n".join([f"Title: {cand.get('title')}", f"Authors: {', '.join((cand.get('authors') or [])[:5])}",
                        f"Year: {cand.get('year') or 'unknown'}", f"Journal: {cand.get('journal') or 'unknown'}"])
    try:
        links = extract_json(llm((settings.PROMPTS_DIR / "find.md").read_text(encoding="utf-8"), prompt)).get("links")
    except ParseError:
        return []
    return [u for u in links if isinstance(u, str)][:5] if isinstance(links, list) else []


def look_web(paths: Paths, papers: list[dict], llm: LLM, today: date | None = None,
             limit: int = settings.WEB_PER_RUN, max_minutes: float | None = None, fetch: Fetch = _polite,
             log: Log = print) -> int:
    """Search the web for the papers the catalogues had no copy of, in the order given, at most ``limit``.
    Returns how many were found. Stops at Claude's usage limit."""
    today = today or date.today()
    have, since = known(paths), (today - timedelta(days=settings.WEB_RETRY_DAYS)).isoformat()
    todo = [c for k, c in one_per_paper(papers).items()
            if k in have and not has_text(have[k]) and str(have[k].get("web") or "") <= since][:limit]
    if not todo:
        return 0
    log(f"searching the web for {len(todo)} papers the catalogues have no free copy of")
    get, n, done, started = Downloader(fetch), 0, 0, time.monotonic()
    for i in range(0, len(todo), WEB_WORKERS):
        if max_minutes is not None and (time.monotonic() - started) / 60 >= max_minutes:
            log("  out of time; the rest is searched for in the next run")
            break
        some = todo[i:i + WEB_WORKERS]

        def one(c: dict) -> dict | None:
            tried: dict[str, str] = {}
            try:
                hit = try_links(c, web_links(c, llm), get, tried)
            except LLMError as exc:
                log(f"  web search: {str(exc)[:200]}")
                return None
            rec = {k: v for k, v in have[paper_key(c)].items() if k != "unasked" or not hit} | {"web": today.isoformat()}
            if hit:
                rec.pop("tried", None)
                return rec | {"date": today.isoformat(), "url": hit[0], "chars": len(hit[1])}
            return rec | ({"tried": dict(list((tried | (rec.get("tried") or {})).items())[:MAX_DOWNLOADS])}
                          if tried else {})

        with ThreadPoolExecutor(WEB_WORKERS) as pool:
            recs = list(pool.map(one, some))
        append_jsonl(paths.texts, [r for r in recs if r])
        n += sum(has_text(r) for r in recs)
        done += sum(bool(r) for r in recs)
        if None in recs:
            break
    log(f"  {done} searched for, {n} found, {(time.monotonic() - started) / 60:.0f} min")
    return n


def _all_places(papers: list[dict], fetch: Fetch, closed: set[str], log: Log) -> Links:
    """OpenAlex's free locations of all ``papers``, asked before anything else: 50 papers cost as much of
    its daily allowance as looking for one title, and find far more."""
    out: Links = {}
    for i in range(0, len(papers), BATCH):
        some = papers[i:i + BATCH]
        try:
            links = from_openalex(some, fetch)
        except Exception as exc:
            log(f"  openalex: no answer ({type(exc).__name__}: ...{str(exc)[-80:]})")
            if "429" in str(exc):
                closed.update(x for x in SOURCES if x.startswith("openalex"))
                break
            continue
        out |= {paper_key(c): links.get(paper_key(c), []) for c in some}
    return out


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
    waiting = Counter(u for r in recs for u in r.get("unasked") or [])
    return "\n".join([f"full texts: {sum(hosts.values())} of {len(recs)} papers looked up",
                      "  found at: " + ", ".join(f"{h} {n}" for h, n in hosts.most_common(25)),
                      "  not found: " + ", ".join(f"{w} {n}" for w, n in why.most_common()),
                      "  still to ask: " + ", ".join(f"{w} {n}" for w, n in waiting.most_common())])
