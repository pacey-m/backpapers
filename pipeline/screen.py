"""Stage 1, screen: a cheap model reads the title and abstract only (prompts/screen.md).

It drops papers that plainly hold no trading rule before their full text is fetched
or sent to the extract model. Anything short of a clear rejection goes on.
"""
from __future__ import annotations

import re

from pipeline import settings
from pipeline.llm import LLM

_REJECT = re.compile(r"\s*\**REJECT\b\**\s*[:\-]?\s*(.*)", re.S)


def applies(cand: dict) -> bool:
    """Only papers found by discovery with a real abstract: the others were chosen by someone."""
    chosen = cand.get("classic") or cand.get("variant") or cand.get("added_by_hand")
    return not chosen and len(cand.get("abstract") or "") >= settings.SCREEN_MIN_ABSTRACT_CHARS


def run(cand: dict, llm: LLM) -> str | None:
    """Why the paper is rejected, or None to read it properly."""
    system = (settings.PROMPTS_DIR / "screen.md").read_text(encoding="utf-8")
    prompt = f"Title: {cand.get('title')}\nAbstract: {cand.get('abstract')}"
    m = _REJECT.match(llm(system, prompt))
    return (m.group(1).strip()[:600] or "not a trading strategy") if m else None
