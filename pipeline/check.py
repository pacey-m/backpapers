"""Stage 2, second reading: a fresh Claude call compares the described rules with the paper (prompts/check.md).

The first trial of whole-paper rewrites (2026-12-29) had avoidable mistakes in about a third of them, all in the
rules and none in the code, so the check comes before the code is written.
"""
from __future__ import annotations

import json

from pipeline import settings, texts
from pipeline.llm import LLM, ParseError, extract_json

FIELDS = ("name", "summary", "rules", "instruments", "rebalance", "replication")


def run(cand: dict, meta: dict, text: str, llm: LLM) -> list[str]:
    """The mistakes a second reader finds in ``meta``'s rules. One "shown" by words that are not in the paper is dropped."""
    which = (f"This entry covers a side strategy of the paper: {cand['variant']}" if cand.get("variant")
             else "This entry should be the paper's main strategy.")
    prompt = "\n".join(["# The paper", "<paper>", text, "</paper>", "", "# The description to check", which,
                        json.dumps({k: meta.get(k) for k in FIELDS}, ensure_ascii=False, indent=1)])
    try:
        found = extract_json(llm((settings.PROMPTS_DIR / "check.md").read_text(encoding="utf-8"), prompt)).get("mistakes")
    except ParseError:
        return []
    out = []
    for m in found if isinstance(found, list) else []:
        if isinstance(m, dict) and m.get("mistake") and (not m.get("quote") or texts.contains(text, str(m["quote"]))):
            out.append(str(m["mistake"]).strip()[:600] + (f' (the paper: "{m["quote"]}")' if m.get("quote") else ""))
    return out
