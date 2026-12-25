"""Pipeline funnel (pipeline/README.md, "Metrics to track").

Share of candidates reaching each stage, the validation pass rate on the first
attempt and after repairs, and how often a human review finds that the code does
not match the paper. Computed from the queue files only.
"""
from __future__ import annotations

from collections import Counter

from pipeline import settings
from pipeline.process import TERMINAL, is_new, pending
from pipeline.store import Paths, read_jsonl


def _pct(n: int, d: int) -> str:
    return f"{n} ({100.0 * n / d:.0f}%)" if d else f"{n}"


def compute(paths: Paths) -> dict:
    """All funnel numbers as a dict (printed by :func:`report`)."""
    seen = read_jsonl(paths.seen)
    cands = read_jsonl(paths.candidates)
    runs = read_jsonl(paths.runs)
    reviews = read_jsonl(paths.human_reviews)

    if not settings.REQUIRE_FULL_TEXT:  # "no_text" skips are back in the queue, not an outcome
        runs = [r for r in runs if r.get("outcome") != "no_text"]
    final: dict[str, dict] = {}
    for r in runs:  # the last terminal record per candidate wins; errors only if nothing else
        if r.get("outcome") in TERMINAL or r["key"] not in final:
            final[r["key"]] = r
    outcomes = Counter(r.get("outcome") for r in final.values())
    failed_at = Counter(r.get("stage") for r in final.values() if r.get("outcome") == "failed")
    reached_code = [r for r in final.values() if (r.get("code_attempts") or 0) > 0]
    first = sum(1 for r in reached_code if r.get("first_try_pass"))
    passed = sum(1 for r in reached_code if r.get("stage") in ("gate", "done") or r.get("outcome") == "published")
    latest_review = {r["id"]: r for r in reviews}
    queue = pending(paths)
    return {
        "seen": len(seen),
        "kept": len(cands),
        "kept_by_replicability": dict(Counter(c.get("replicability") for c in cands if not c.get("variant"))),
        "variants": sum(1 for c in cands if c.get("variant")),
        "processed": len(final),
        "outcomes": dict(outcomes),
        "failed_at_stage": dict(failed_at),
        "reached_code": len(reached_code),
        "first_try_pass": first,
        "pass_after_repairs": passed,
        "human_reviews": len(latest_review),
        "human_match": sum(1 for r in latest_review.values() if r.get("matches_paper")),
        "human_mismatch": sum(1 for r in latest_review.values() if not r.get("matches_paper")),
        "queue_eligible": len(queue),
        "queue_new": sum(1 for c in queue if is_new(c)),
    }


def report(paths: Paths | None = None) -> str:
    """Readable funnel."""
    m = compute(paths or Paths.default())
    o = m["outcomes"]
    k, c = m["kept"] - m["variants"], m["reached_code"]
    p = m["processed"] - o.get("no_text", 0)   # sent to Claude
    lines = [
        "Backpapers pipeline funnel",
        f"  papers looked at (seen)          {m['seen']}",
        f"  kept by the cheap filter         {_pct(k, m['seen'])}   "
        + ", ".join(f"{a} {b}" for a, b in sorted(m["kept_by_replicability"].items(), key=lambda x: str(x[0]))),
        f"  extra strategies queued from multi-strategy papers   {m['variants']}",
        f"  skipped: no open full text       {o.get('no_text', 0)}   (no Claude calls)",
        f"  processed by Claude              {_pct(p, k)}",
        f"    published (active)             {_pct(o.get('published', 0), p)}",
        f"    listed as not replicable       {_pct(o.get('not_replicable', 0), p)}",
        f"    rejected (not a strategy)      {_pct(o.get('rejected', 0), p)}",
        f"    failed                         {_pct(o.get('failed', 0), p)}   "
        + ", ".join(f"at {a} {b}" for a, b in sorted(m["failed_at_stage"].items())),
        f"    errors (will be retried)       {o.get('error', 0)}",
        f"    waiting for data               {o.get('deferred', 0)}   (minute history the vault is collecting)",
        f"  reached the code stage           {c}",
        f"    validation passed first try    {_pct(m['first_try_pass'], c)}",
        f"    passed after repairs (<= {settings.CODE_REPAIR_ROUNDS})    {_pct(m['pass_after_repairs'], c)}",
        f"  human reviews                    {m['human_reviews']}: code matched the paper {m['human_match']}, "
        f"did not {m['human_mismatch']}",
        f"  still in the queue (eligible)    {m['queue_eligible']}: new papers {m['queue_new']}, "
        f"older backlog {m['queue_eligible'] - m['queue_new']} (only with --backlog)",
    ]
    return "\n".join(lines)
