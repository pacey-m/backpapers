"""From a downloaded page or PDF to the text Claude reads: read in memory, never stored in the repo.

Where the paper's free copy is found: pipeline/texts.py.
"""
from __future__ import annotations

import io
import os
import re
import shutil
import subprocess
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable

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
        text, n = "\n\n".join((page.extract_text() or "") for page in reader.pages).strip(), len(reader.pages)
    except Exception:  # a malformed PDF must not stop the pipeline
        return None
    # Pictures of pages (an older paper that was scanned), or letters stored under a code of the PDF's own, which
    # come out as gibberish (many old NBER papers): either way the pages can still be read by eye.
    gibberish = len(text) > 5000 and not _ENGLISH.search(text)
    if len(text) < SCAN_CHARS_PER_PAGE * n or gibberish:
        seen = ocr(data) or ""
        text = seen if gibberish and seen else max(text, seen, key=len)
    return text or None


SCAN_CHARS_PER_PAGE = 300
_ENGLISH = re.compile(r"(?i)\b(?:the|and|der|die|les|los|dan|yang)\b")
OCR_PAGES = 90               # of a longer scan, the first ones
OCR_TIMEOUT_S = 120          # per page image, and for turning the PDF into images
_one_scan = threading.Lock()


def ocr(data: bytes) -> str | None:
    """The text of a scanned PDF, read from its pictures by Tesseract (free, on this machine); None where that
    or poppler is not installed (`apt-get install tesseract-ocr poppler-utils`)."""
    if not (shutil.which("tesseract") and shutil.which("pdftoppm")):
        return None
    env = {"PATH": os.environ.get("PATH", ""), "OMP_THREAD_LIMIT": "1"}       # files from the web: no secrets near them

    def run(*cmd: str) -> str:
        return subprocess.run(cmd, capture_output=True, timeout=OCR_TIMEOUT_S, env=env, check=True).stdout.decode("utf-8", "replace")

    with _one_scan, tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "paper.pdf"
        source.write_bytes(data)
        try:
            run("pdftoppm", "-r", "200", "-gray", "-png", "-l", str(OCR_PAGES), str(source), str(Path(folder) / "page"))
            pages = sorted(Path(folder).glob("page*.png"))
            with ThreadPoolExecutor(os.cpu_count() or 2) as pool:
                return "\n\n".join(pool.map(lambda p: run("tesseract", str(p), "stdout"), pages)).strip() or None
        except (subprocess.SubprocessError, OSError):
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


_LEADER = re.compile(r"(?m)^[^\n]*(?:\.{5,}|(?:\. ){5,}|…{2,})[ \t.]*(?:\d{1,3}|[ivxlc]{1,6})[ \t]*$\n?")      # "3.1 Data ..... 12"
INDEX_RE = re.compile(r"(?im)^[ \t]*(?:(?:subject|author|name|general) )?index[ \t]*$")
_ENTRY = re.compile(r"^[^\d\n]{2,90}?,?[ \t]+\d{1,3}(?:[ \t]*[-–][ \t]*\d{1,3})?(?:,[ \t]*\d{1,3}(?:[ \t]*[-–][ \t]*\d{1,3})?)*[ \t]*$")
INDEX_LINES = 20          # lines of an index judged at a time; most must be a term and its pages


def strip_indexes(text: str) -> str:
    """The text without the page lists of a book or thesis: the dotted lines of its table of contents, and
    the index at its end (only as far as the lines really are terms with page numbers)."""
    text = _LEADER.sub("", text)
    out, pos = [], 0
    for m in INDEX_RE.finditer(text):
        if m.start() < max(pos, len(text) * 3 // 4):
            continue
        end = m.end()
        while end < len(text):
            lines = text[end:].split("\n", INDEX_LINES + 1)[:INDEX_LINES + 1]
            full = [x for x in lines if x.strip()]
            if sum(bool(_ENTRY.match(x.strip())) for x in full) < max(5, 0.6 * len(full)):
                break
            end = min(end + sum(len(x) + 1 for x in lines), len(text))
        if end > m.end():
            out.append(text[pos:m.start()])
            pos = end
    out.append(text[pos:])
    return "\n\n".join(p.strip() for p in out if p.strip())


def shorten(text: str, source: str) -> tuple[str, str]:
    """(the text without reference lists, proof appendices and indexes, ``source`` with what was removed).
    Everything else stays, tables and the other appendices included; pictures never were in the text."""
    short = strip_proof_appendices(strip_references(strip_indexes(text)))
    if len(short) < len(text):
        source += f", references and proofs removed ({len(text) - len(short):,} characters)"
    return short, source
