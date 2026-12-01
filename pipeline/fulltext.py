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


def fetch_text(cand: dict, fetch: Fetch = http_get, min_chars: int = 5000) -> tuple[str | None, str]:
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
