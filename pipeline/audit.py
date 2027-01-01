"""Grades a library entry written from the whole paper: is it a copy of what the authors tested? (prompts/audit.md)

Entries from before 2027-01-01 were allowed to make up a trading rule or move it to another market (owner's
decision that day: only copies). One call decides whether an entry stays as it is or is written again.
"""
from __future__ import annotations

import json

from pipeline import check, settings
from pipeline.llm import LLM, ParseError, extract_json

#: Grade -> the meta.json's replication.confidence. "rewrite" is not a grade to keep: the paper is read again.
CONFIDENCE = {"exact": "high", "close": "medium", "loose": "low"}


def run(cand: dict, meta: dict, text: str, llm: LLM) -> tuple[str, str]:
    """(grade, why). An answer that cannot be read counts as "rewrite": the full reading then decides."""
    which = f"The entry covers a side strategy of the paper: {cand['variant']}" if cand.get("variant") else ""
    prompt = "\n".join(["# The paper", "<paper>", text, "</paper>", "", "# The entry to grade", which,
                        json.dumps({k: meta.get(k) for k in check.FIELDS}, ensure_ascii=False, indent=1)])
    try:
        found = extract_json(llm((settings.PROMPTS_DIR / "audit.md").read_text(encoding="utf-8"), prompt))
    except ParseError:
        return "rewrite", ""
    grade = str(found.get("grade") or "").strip().lower()
    return (grade if grade in CONFIDENCE else "rewrite"), str(found.get("why") or "").strip()[:500]
