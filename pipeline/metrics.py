"""Pipeline funnel (pipeline/README.md, "Metrics to track").

Share of candidates reaching each stage, the validation pass rate on the first
attempt and after repairs, and how often a human review finds that the code does
not match the paper. Computed from the queue files only.
"""
from __future__ import annotations

from collections import Counter

from pipeline import settings
from pipeline.process import TERMINAL, from_abstract, pending, to_audit
from pipeline.store import Paths, read_jsonl


def _pct(n: int, d: int) -> str:
    return f"{n} ({100.0 * n / d:.0f}%)" if d else f"{n}"


def compute(paths: Paths) -> dict:
    """All funnel numbers as a dict (printed by :func:`report`)."""
    seen = read_jsonl(paths.seen)
    cands = read_jsonl(paths.candidates)
    runs = read_jsonl(paths.runs)
    reviews = read_jsonl(paths.human_reviews)

    runs = [r for r in runs if r.get("outcome") != "no_text"]     # still waiting, not an outcome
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
    guessed = from_abstract(runs)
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
        "library_from_abstract": sum(r["outcome"] == "published" for r in guessed.values()),
        "library_to_grade": len(to_audit(runs, paths.strategies)),
        "queue_eligible": len(queue),
        "queue_new": len(pending(paths, backlog=False)),
    }


def report(paths: Paths | None = None) -> str:
    """Readable funnel."""
    m = compute(paths or Paths.default())
    o = m["outcomes"]
    k, c = m["kept"] - m["variants"], m["reached_code"]
    p = m["processed"]   # sent to Claude
    lines = [
        "Backpapers pipeline funnel",
        f"  papers looked at (seen)          {m['seen']}",
        f"  kept by the cheap filter         {_pct(k, m['seen'])}   "
        + ", ".join(f"{a} {b}" for a, b in sorted(m["kept_by_replicability"].items(), key=lambda x: str(x[0]))),
        f"  extra strategies queued from multi-strategy papers   {m['variants']}",
        f"  processed by Claude              {_pct(p, k)}",
        f"    published (active)             {_pct(o.get('published', 0), p)}",
        f"    listed as not replicable       {_pct(o.get('not_replicable', 0), p)}",
        f"    rejected (not a strategy)      {_pct(o.get('rejected', 0), p)}",
        f"    retired after a full reading   {_pct(o.get('retired', 0), p)}",
        f"    loose copies kept              {_pct(o.get('loose', 0), p)}",
        f"    failed                         {_pct(o.get('failed', 0), p)}   "
        + ", ".join(f"at {a} {b}" for a, b in sorted(m["failed_at_stage"].items())),
        f"    errors (will be retried)       {o.get('error', 0)}",
        f"    waiting for data               {o.get('deferred', 0)}   (minute history the vault is collecting)",
        f"  library entries written from an abstract only: {m['library_from_abstract']}   (rewritten once the text is found)",
        f"  library entries still to compare with their paper: {m['library_to_grade']}",
        f"  reached the code stage           {c}",
        f"    validation passed first try    {_pct(m['first_try_pass'], c)}",
        f"    passed after repairs (<= {settings.CODE_REPAIR_ROUNDS})    {_pct(m['pass_after_repairs'], c)}",
        f"  human reviews                    {m['human_reviews']}: code matched the paper {m['human_match']}, "
        f"did not {m['human_mismatch']}",
        f"  still in the queue (eligible)    {m['queue_eligible']}: new papers {m['queue_new']}, "
        f"older backlog {m['queue_eligible'] - m['queue_new']} (only with --backlog)",
    ]
    return "\n".join(lines)
