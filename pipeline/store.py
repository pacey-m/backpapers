"""Shared helpers: queue files (JSON Lines), paper identities and HTTP.

Queue files in pipeline/queue/ (all append-only JSON Lines, committed):

* ``seen.jsonl``        every paper discover looked at, kept or not (dedupe memory)
* ``candidates.jsonl``  papers that passed the cheap filter (the work queue)
* ``runs.jsonl``        one record per processing attempt (outcome, stage, repairs)
* ``texts.jsonl``       where each paper's free full text is, or that none was found (pipeline/texts.py)
* ``human_reviews.jsonl`` a person's verdict on an AI-generated strategy
* ``papers.csv``        readable register of every paper processed or in the library (title,
  authors, outcome, strategy id). Rebuilt from the files above after each run; never edit it.
"""
from __future__ import annotations

import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from pipeline import settings


# --------------------------------------------------------------------------- #
# paths (injectable, so tests can work in a temporary folder)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Paths:
    """Every folder the pipeline reads or writes."""

    root: Path
    strategies: Path
    queue: Path
    review: Path
    staging: Path

    @classmethod
    def default(cls) -> "Paths":
        return cls(root=settings.ROOT, strategies=settings.ROOT / "strategies", queue=settings.QUEUE_DIR,
                   review=settings.REVIEW_DIR, staging=settings.STAGING_DIR)

    @classmethod
    def under(cls, root: Path) -> "Paths":
        """Same layout below another root (tests)."""
        root = Path(root)
        return cls(root=root, strategies=root / "strategies", queue=root / "pipeline" / "queue",
                   review=root / "pipeline" / "review", staging=root / "pipeline" / "staging")

    @property
    def seen(self) -> Path:
        return self.queue / "seen.jsonl"

    @property
    def candidates(self) -> Path:
        return self.queue / "candidates.jsonl"

    @property
    def runs(self) -> Path:
        return self.queue / "runs.jsonl"

    @property
    def texts(self) -> Path:
        return self.queue / "texts.jsonl"

    @property
    def archive(self) -> Path:
        return self.queue / "archive.jsonl"

    @property
    def reopen(self) -> Path:
        return self.queue / "reopen.jsonl"

    @property
    def human_reviews(self) -> Path:
        return self.queue / "human_reviews.jsonl"

    @property
    def register(self) -> Path:
        return self.queue / "papers.csv"


# --------------------------------------------------------------------------- #
# JSON Lines
# --------------------------------------------------------------------------- #
def read_jsonl(path: Path) -> list[dict]:
    """All records of a JSON Lines file ([] if it does not exist). Bad lines are skipped."""
    path = Path(path)
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def append_jsonl(path: Path, records: list[dict]) -> None:
    """Append records (one JSON object per line, LF endings)."""
    if not records:
        return
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        for r in records:
            fh.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


def write_json(path: Path, obj) -> None:
    """Pretty JSON with LF endings and a final newline (meta.json and reports)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def write_text(path: Path, text: str) -> None:
    """Text file with LF endings (strategy.py, notes)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text.replace("\r\n", "\n"))


# --------------------------------------------------------------------------- #
# paper identities (dedupe by DOI, arXiv id and normalised title)
# --------------------------------------------------------------------------- #
_ARXIV_DOI = re.compile(r"^10\.48550/arxiv\.(.+)$", re.I)
_ARXIV_VERSION = re.compile(r"v\d+$")


def norm_doi(doi: str | None) -> str | None:
    """'https://doi.org/10.1/ABC' -> '10.1/abc' (None if empty)."""
    if not doi:
        return None
    d = doi.strip().lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/", "doi:"):
        if d.startswith(prefix):
            d = d[len(prefix):]
    return d or None


def norm_arxiv(arxiv_id: str | None) -> str | None:
    """'http://arxiv.org/abs/2401.01234v2' -> '2401.01234' (None if empty)."""
    if not arxiv_id:
        return None
    a = arxiv_id.strip()
    for marker in ("arxiv.org/abs/", "arxiv.org/pdf/"):
        if marker in a:
            a = a.split(marker, 1)[1]
    a = a.removeprefix("arXiv:").removeprefix("arxiv:").removesuffix(".pdf")
    return _ARXIV_VERSION.sub("", a) or None


def arxiv_from_doi(doi: str | None) -> str | None:
    """arXiv's own DOIs (10.48550/arXiv.2401.01234) name the arXiv id."""
    m = _ARXIV_DOI.match(norm_doi(doi) or "")
    return norm_arxiv(m.group(1)) if m else None


def norm_title(title: str | None) -> str | None:
    """Lowercase ASCII letters and digits only, single spaces (None if empty)."""
    if not title:
        return None
    t = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode("ascii").lower()
    t = re.sub(r"[^a-z0-9]+", " ", t).strip()
    return t or None


def identities(doi: str | None = None, arxiv_id: str | None = None, title: str | None = None) -> set[str]:
    """Dedupe keys for one paper, e.g. {'doi:10.1/x', 'arxiv:2401.01234', 'title:...'}."""
    out = set()
    d = norm_doi(doi)
    a = norm_arxiv(arxiv_id) or arxiv_from_doi(d)
    t = norm_title(title)
    if d:
        out.add(f"doi:{d}")
    if a:
        out.add(f"arxiv:{a}")
    if t and len(t) >= 12:  # very short titles ("Momentum") would collide
        out.add(f"title:{t}")
    return out


def record_identities(rec: dict) -> set[str]:
    """Identities of a candidate/seen record."""
    return identities(rec.get("doi"), rec.get("arxiv_id"), rec.get("title"))


def library_papers(strategies_dir: Path) -> dict[str, set[str]]:
    """{strategy id: identities of its paper} for every strategies/*/meta.json."""
    out: dict[str, set[str]] = {}
    for p in sorted(Path(strategies_dir).glob("*/meta.json")):
        try:
            paper = (json.loads(p.read_text(encoding="utf-8")).get("paper") or {})
        except (OSError, json.JSONDecodeError):
            continue
        out[p.parent.name] = identities(paper.get("doi"), paper.get("arxiv_id"), paper.get("title"))
    return out


def library_identities(strategies_dir: Path) -> set[str]:
    """Identities of every paper already in strategies/*/meta.json."""
    return set().union(*library_papers(strategies_dir).values())


def candidate_key(rec: dict) -> str:
    """Stable key of a candidate: arXiv id, else DOI, else normalised title."""
    a = norm_arxiv(rec.get("arxiv_id")) or arxiv_from_doi(rec.get("doi"))
    if a:
        return f"arxiv:{a}"
    d = norm_doi(rec.get("doi"))
    if d:
        return f"doi:{d}"
    return f"title:{norm_title(rec.get('title')) or 'untitled'}"


# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #
class HttpError(RuntimeError):
    """A download failed after retries."""


class _Redirects(urllib.request.HTTPRedirectHandler):
    """Follows a redirect only to an allowed address."""

    def __init__(self, allowed: Callable[[str], bool]) -> None:
        self.allowed = allowed

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not self.allowed(newurl):
            raise HttpError(f"leads to a site that is not opened: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class Page(bytes):
    """What a download returned; ``url`` is where it came from in the end, after any redirects."""

    url: str = ""


def http_get(url: str, timeout: float = settings.HTTP_TIMEOUT_S, retries: int = 3,
             accept: str | None = None, data: bytes | None = None,
             allowed: Callable[[str], bool] | None = None) -> bytes:
    """GET ``url`` (POST with JSON ``data``) and return the body (a Page). Retries 429/5xx and network errors with backoff.

    A 404 raises immediately. Nothing identifying the user is sent (generic User-Agent). Some
    publishers' links hold spaces or accents, which are encoded here (what is encoded already stays).
    A redirect to an address that is not ``allowed`` is not followed.
    """
    url = urllib.parse.quote(url, safe="%/:=&?~#+!$,;'@()*[]")
    headers = {"User-Agent": settings.USER_AGENT}
    if accept:
        headers["Accept"] = accept
    if data is not None:
        headers["Content-Type"] = "application/json"
    # cookies within one request: some journals redirect in circles until the one they set comes back
    open_url = (urllib.request.build_opener(_Redirects(allowed), urllib.request.HTTPCookieProcessor()).open
                if allowed else urllib.request.urlopen)
    last: Exception | None = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with open_url(req, timeout=timeout) as resp:
                page = Page(resp.read())
                page.url = getattr(resp, "url", None) or url
                return page
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code not in (408, 429, 500, 502, 503, 504):
                raise HttpError(f"HTTP {exc.code} for {url}") from exc
            wait = exc.headers.get("Retry-After") if exc.headers else None
            delay = float(wait) if wait and wait.isdigit() else 5.0 * (attempt + 1)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            last = exc
            delay = 5.0 * (attempt + 1)
        if attempt < retries:
            time.sleep(min(delay, 60.0))
    raise HttpError(f"GET {url} failed: {last}")
