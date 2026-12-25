"""Open full text of a paper, read in memory and never stored in the repo.

Order: arXiv HTML (most papers since late 2023), arXiv PDF, then the open-access
PDF that OpenAlex lists. If none is available, the extract stage works from the
abstract alone and says so in the review note. SSRN is never fetched.
"""
from __future__ import annotations

import io
import re
from html.parser import HTMLParser
from typing import Callable

from pipeline.store import HttpError, http_get, norm_arxiv

Fetch = Callable[[str], bytes]
SKIP_TAGS = {"script", "style", "nav", "header", "footer", "noscript", "svg", "button", "form"}
BLOCK_TAGS = {"p", "div", "section", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr", "br", "table",
              "figcaption", "caption", "blockquote", "pre", "article"}


class _TextOnly(HTMLParser):
    """Collects visible text; MathML is replaced by its LaTeX ``alttext`` when present."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0
        self.math = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self.skip += 1
        elif tag == "math":
            alt = dict(attrs).get("alttext")
            if alt and not self.skip:
                self.parts.append(f" ${alt}$ ")
            self.math += 1
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self.skip:
            self.skip -= 1
        elif tag == "math" and self.math:
            self.math -= 1
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip and not self.math:
            self.parts.append(data)


def html_to_text(html: str) -> str:
    """Visible text of an HTML page with paragraph breaks kept."""
    p = _TextOnly()
    p.feed(html)
    text = "".join(p.parts)
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()


def pdf_to_text(data: bytes) -> str | None:
    """Text of a PDF held in memory (None if pypdf is not installed or the PDF is unreadable).

    Publisher "PDF" links often return an HTML landing or paywall page, so anything that
    does not start like a PDF is rejected without parsing.
    """
    if not data.lstrip()[:5].startswith(b"%PDF"):
        return None
    try:
        import logging

        from pypdf import PdfReader
        logging.getLogger("pypdf").setLevel(logging.ERROR)   # malformed-PDF chatter is not useful here
    except ImportError:
        return None
    try:
        reader = PdfReader(io.BytesIO(data))
        return "\n\n".join((page.extract_text() or "") for page in reader.pages).strip() or None
    except Exception:  # a malformed PDF must not stop the pipeline
        return None


_NUMBER = r"(?:(?:\d{1,2}|[IVX]{1,5})\s*[.)]?\s*)?"
REFERENCES_RE = re.compile(rf"(?im)^[ \t]*{_NUMBER}(?:R ?EFERENCES?(?: CITED)?|BIBLIOGRAPHY|WORKS CITED|"
                           r"LITERATURE CITED)[ \t]*:?[ \t]*\d{0,3}[ \t]*$")
# What may follow a reference list and must be kept.
AFTER_RE = re.compile(r"(?m)^[ \t]*(?:(?:Online |Internet |Web )?(?:Appendix|APPENDIX|Appendices|APPENDICES|Annex)\b(?![ \t]*[A-Z0-9.]{0,4}[ \t]*,)|"
                      r"(?:Table|TABLE|Figure|FIGURE|Exhibit|EXHIBIT)[ \t]+(?:[A-Z]\.?)?(?:\d+|[IVX]+)\b)(?![ \t]*[A-Z0-9.]{0,4}[ \t]*,)")
_YEAR = re.compile(r"\b(?:19|20)\d\d[a-z]?\b")
APPENDIX_RE = re.compile(r"(?m)^[ \t]*(?:Online |Internet |Web )?(?:Appendix|APPENDIX)\b(?![ \t]*[A-Z0-9.]{0,4}[ \t]*,)[^\n]{0,80}$")
_PROOF = re.compile(r"\b(?:Proofs?|Lemma|Theorem|Corollary|Proposition)\b")
_RULE_WORDS = re.compile(r"(?i)variable (?:definition|construction)|data (?:definition|source)|trading (?:rule|strateg|signal)|"
                         r"portfolio (?:construction|formation|sort)|rebalanc|holding period|we (?:buy|sell|sort|go long)")
PROOF_WORDS_PER_1000 = 1.0   # this many proof words per 1,000 characters marks a mathematical appendix
REF_BLOCK = 1500          # characters judged at a time
REF_MIN_YEARS = 4         # a block of a reference list names at least this many years


def _reference_end(text: str, start: int) -> int:
    """Where the reference list that begins at ``start`` stops looking like one."""
    after = AFTER_RE.search(text, start)
    limit = after.start() if after else len(text)
    pos = start
    while pos < limit:
        end = min(pos + REF_BLOCK, limit)
        if end < limit:
            end = text.rfind("\n", pos, end) + 1 or end
            if end <= pos:
                end = min(pos + REF_BLOCK, limit)
        # the last, short block needs proportionally fewer years
        if len(_YEAR.findall(text[pos:end])) < min(REF_MIN_YEARS, (end - pos) * REF_MIN_YEARS // REF_BLOCK):
            break
        pos = end
    return pos


def strip_references(text: str) -> str:
    """The text without its reference list(s). Appendices, tables and figures are kept.

    A heading in the first quarter is a table of contents entry, not the list. Text is removed
    only while it reads like a bibliography (many years), so a wrong match removes nothing.
    """
    out, pos = [], 0
    for m in REFERENCES_RE.finditer(text):
        if m.start() < max(pos, len(text) // 4):
            continue
        end = _reference_end(text, m.end())
        if end > m.end():
            out.append(text[pos:m.start()])
            pos = end
    out.append(text[pos:])
    return "\n\n".join(p.strip() for p in out if p.strip())


def strip_proof_appendices(text: str) -> str:
    """The text without appendices that are only proofs and derivations.

    Every other appendix stays: they often define the signal. A section runs to the next appendix,
    reference list, table or figure, and stays if it mentions anything about building the rule.
    """
    out, pos = [], 0
    for m in APPENDIX_RE.finditer(text):
        if m.start() < max(pos, len(text) // 4):
            continue
        ends = [x.start() for x in (AFTER_RE.search(text, m.end()), REFERENCES_RE.search(text, m.end())) if x]
        end = min(ends, default=len(text))
        section = text[m.start():end]
        if len(_PROOF.findall(section)) * 1000 >= PROOF_WORDS_PER_1000 * len(section) and not _RULE_WORDS.search(section):
            out.append(text[pos:m.start()])
            pos = end
    out.append(text[pos:])
    return "\n\n".join(p.strip() for p in out if p.strip())


def fetch_text(cand: dict, fetch: Fetch = http_get, min_chars: int = 5000) -> tuple[str | None, str]:
    """(full text without references and proof appendices, or None; description of where it came from)."""
    text, source = _open_text(cand, fetch, min_chars)
    if text is None:
        return None, source
    short = strip_proof_appendices(strip_references(text))
    if len(short) < len(text):
        source += f", references and proofs removed ({len(text) - len(short):,} characters)"
    return short, source


def _open_text(cand: dict, fetch: Fetch, min_chars: int) -> tuple[str | None, str]:
    """(full text or None, description of where it came from)."""
    tried = []
    aid = norm_arxiv(cand.get("arxiv_id"))
    if aid:
        try:
            text = html_to_text(fetch(f"https://arxiv.org/html/{aid}").decode("utf-8", "replace"))
            if len(text) >= min_chars:
                return text, f"arXiv HTML (https://arxiv.org/html/{aid})"
            tried.append("arXiv HTML too short")
        except HttpError as exc:
            tried.append(f"arXiv HTML: {exc}")
        try:
            text = pdf_to_text(fetch(f"https://arxiv.org/pdf/{aid}"))
            if text and len(text) >= min_chars:
                return text, f"arXiv PDF (https://arxiv.org/pdf/{aid}), read in memory"
            tried.append("arXiv PDF unreadable" if text is None else "arXiv PDF too short")
        except HttpError as exc:
            tried.append(f"arXiv PDF: {exc}")
    pdf = cand.get("pdf_url")
    if pdf and "ssrn.com" not in pdf.lower():
        try:
            text = pdf_to_text(fetch(pdf))
            if text and len(text) >= min_chars:
                return text, f"open-access PDF ({pdf}), read in memory"
            tried.append("open-access PDF unreadable or too short")
        except HttpError as exc:
            tried.append(f"open-access PDF: {exc}")
    return None, "abstract only (" + ("; ".join(tried) if tried else "no open full text") + ")"
