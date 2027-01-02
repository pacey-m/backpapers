"""The daily watchdog: does everything that should happen still happen?

    python -m engine.health [--vault DIR]     prints what is wrong; exit code 1 if anything is

GitHub emails the owner about a run that fails, but not about one that never starts, stops early or
publishes old results. ``.github/workflows/health.yml`` runs this once a day and fails when something
stands still, so there is one kind of alarm for everything: GitHub's email about a failed run. It
repeats every day until the cause is gone. What to do about it: docs/MAINTENANCE.md.

Only the standard library is used, so nothing has to be installed first.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from engine import publish

ROOT = publish.ROOT
#: Days without the thing happening before it counts as stopped. Each happens every day.
MAX_DAYS = {"prices": 2, "accounts": 3, "futures": 4, "website": 2, "pipeline.yml": 3, "texts.yml": 3, "daily.yml": 2}
#: A daily run takes minutes, after a change to the engine about 45. GitHub ends a machine's work at 150.
MAX_DAILY_MINUTES = 120
#: Papers: errors of the pipeline itself in the last days, and the share that may fail.
PAPER_DAYS, MAX_CRASHES, MAX_FAILED_SHARE, MIN_PAPERS = 2, 2, 0.25, 20
#: Written by a Claude session that found something only the owner can decide (docs/MAINTENANCE.md).
NOTE = "docs/NEEDS_OWNER.md"


def when(text: str | None) -> datetime | None:
    """A UTC time as GitHub, status.json, purchases.csv and state.json write it (None if there is none)."""
    if not text:
        return None
    at = datetime.fromisoformat(text.replace("Z", "+00:00"))
    return at if at.tzinfo else at.replace(tzinfo=timezone.utc)


def stopped(name: str, what: str, last: datetime | None, now: datetime) -> list[str]:
    """A problem if ``last`` is more than MAX_DAYS[name] ago."""
    if last is not None and now - last <= timedelta(days=MAX_DAYS[name]):
        return []
    return [f"{what}: {'never' if last is None else f'not since {last:%Y-%m-%d %H:%M} UTC'}"]


def papers(runs: list[dict], now: datetime) -> list[str]:
    """Problems in the pipeline's latest records (pipeline/queue/runs.jsonl)."""
    since = f"{now - timedelta(days=PAPER_DAYS):%Y-%m-%d}"
    recent = [r for r in runs if str(r.get("date") or "") >= since and r.get("stage") != "llm"]
    crashes = Counter(str(r.get("reason") or "").split(":")[0] for r in recent if r.get("stage") == "crash")
    out = [f"the pipeline crashed on {n} papers in {PAPER_DAYS} days: {name}" for name, n in crashes.items() if n > MAX_CRASHES]
    failed = [r for r in recent if r.get("outcome") == "failed"]
    if len(recent) >= MIN_PAPERS and len(failed) > MAX_FAILED_SHARE * len(recent):
        out.append(f"{len(failed)} of the last {len(recent)} papers failed")
    return out


def github(path: str) -> dict:
    """GET from this repository's GitHub API (GH_TOKEN)."""
    repo = os.environ.get("GITHUB_REPOSITORY", "pacey-m/backpapers")
    p = subprocess.run(["gh", "api", f"repos/{repo}/{path}"], capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(p.stdout)


def problems(vault: Path, now: datetime, root: Path = ROOT, api=github, published=publish.published) -> list[str]:
    """Everything that is wrong, one line each."""
    status = json.loads((vault / "data" / "status.json").read_text(encoding="utf-8"))
    out = stopped("prices", "prices collected (backpapers-data, workflow collect)", when(status.get("updated")), now)
    out += stopped("accounts", "company accounts collected (backpapers-data, workflow collect)", when(status.get("accounts")), now)
    with open(vault / "data" / "futures" / "purchases.csv", encoding="utf-8", newline="") as fh:
        bought = max((row["time"] for row in csv.DictReader(fh)), default=None)
    out += stopped("futures", "futures prices bought (backpapers-data, workflow collect)", when(bought), now)
    out += stopped("website", "results published on the branch live (workflow daily)", when(published(root).get("published")), now)
    for name in ("pipeline.yml", "texts.yml", "daily.yml"):
        good = api(f"actions/workflows/{name}/runs?status=success&per_page=1")["workflow_runs"]
        out += stopped(name, f"a successful run of {name}", when(good[0]["updated_at"]) if good else None, now)
        if good and name == "daily.yml":
            took = (when(good[0]["updated_at"]) - when(good[0]["run_started_at"])).total_seconds() / 60
            if took > MAX_DAILY_MINUTES:
                out.append(f"the last daily run took {took:.0f} minutes (normally under 60)")
    for check in api("commits/live/check-runs")["check_runs"]:
        if check["conclusion"] in ("failure", "timed_out", "cancelled"):
            out.append(f"the website was not built: {check['name']} ended with {check['conclusion']}")
    lines = (root / "pipeline" / "queue" / "runs.jsonl").read_text(encoding="utf-8").splitlines()
    out += papers([json.loads(x) for x in lines if x.strip()], now)
    if (root / NOTE).exists():
        out.append(f"something needs the owner's decision, see {NOTE}")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m engine.health", description=__doc__.splitlines()[0])
    ap.add_argument("--vault", type=Path, default=ROOT.parent / "backpapers-data", help="the data vault's folder")
    found = problems(ap.parse_args(argv).vault, datetime.now(timezone.utc))
    for p in found:
        print(f"::error::{p}")
    print(f"{len(found)} problem(s)" if found else "everything is running")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
