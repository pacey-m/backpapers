"""Tokens of every Claude call, in pipeline/queue/tokens.jsonl (``python -m pipeline tokens``).

The pipeline is the only thing in this repo (or the data vault) that calls Claude. One line
per call: the step, the model, the paper and Claude Code's own counts. ``thinking`` is part
of ``output``. ``usd`` is the API-price estimate; a subscription bills nothing per call.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone

from pipeline.store import Paths, append_jsonl, read_jsonl

FIELDS = ("input", "cache_write", "cache_read", "output", "thinking")


def watch(llm, paths: Paths, step: str, paper: dict) -> None:
    """Log every call ``llm`` makes. ``paper["key"]`` is read at the time of the call."""
    def on_call(data: dict | None) -> None:
        d = data or {}
        u = d.get("usage") or {}
        append_jsonl(paths.queue / "tokens.jsonl", [{
            "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "run": os.environ.get("GITHUB_RUN_ID"),
            "step": step, "model": llm.model, "effort": llm.effort, "key": paper.get("key"),
            "ok": bool(d) and not d.get("is_error"),
            "input": u.get("input_tokens") or 0,
            "cache_write": u.get("cache_creation_input_tokens") or 0,
            "cache_read": u.get("cache_read_input_tokens") or 0,
            "output": u.get("output_tokens") or 0,
            "thinking": (u.get("output_tokens_details") or {}).get("thinking_tokens") or 0,
            "usd": d.get("total_cost_usd") or 0.0,
        }])

    llm.on_call = on_call


def report(paths: Paths, since: str = "") -> str:
    """Totals per step and model, for calls on or after ``since`` (YYYY-MM-DD)."""
    rows = [r for r in read_jsonl(paths.queue / "tokens.jsonl") if r["time"] >= since]
    if not rows:
        return "no Claude calls logged yet"
    groups: dict[tuple, list[dict]] = {}
    for r in rows:
        groups.setdefault((r["step"], r["model"] or "default"), []).append(r)
    head = f"{'step':8} {'model':20} {'calls':>6}" + "".join(f"{f:>13}" for f in FIELDS) + f"{'usd':>9}"
    lines = [f"Claude calls {rows[0]['time'][:10]} to {rows[-1]['time'][:10]} (UTC)", head]
    for (step, model), g in [*sorted(groups.items()), (("total", ""), rows)]:
        lines.append(f"{step:8} {model:20} {len(g):6}" + "".join(f"{sum(r[f] for r in g):13,}" for f in FIELDS)
                     + f"{sum(r['usd'] for r in g):9.2f}")
    papers = len({r["key"] for r in rows if r["key"]})
    if papers:
        lines.append(f"{papers} papers, ${sum(r['usd'] for r in rows) / papers:.3f} each")
    return "\n".join(lines)
