"""``python -m pipeline.resume``: start the pipeline again once Claude's usage limit is over (resume.yml, every half hour).

A run that stops at the limit notes when it ends (cycle.resume_later -> queue/resume_at.txt). One run is
started per note: as soon as any run began after that time, there is nothing to do until the next note.
Standard library only, so the check takes seconds.
"""
from __future__ import annotations

import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from engine.health import github, when

NOTE = Path(__file__).resolve().parent / "queue" / "resume_at.txt"
WORKFLOW = "pipeline.yml"


def due(note: Path, now: datetime, api=github) -> bool:
    """True if the limit noted in ``note`` is over and no pipeline run has begun since."""
    if not note.exists():
        return False
    at = when(note.read_text(encoding="utf-8").strip())
    if now < at:
        return False
    runs = api(f"actions/workflows/{WORKFLOW}/runs?per_page=1")["workflow_runs"]
    return not runs or when(runs[0]["created_at"]) < at


def main() -> int:
    if os.environ.get("CHAIN_RUNS", "").strip().lower() == "no" or not due(NOTE, datetime.now(timezone.utc)):
        print("nothing to start")
        return 0
    print("the usage limit is over: starting the next pipeline run")
    return subprocess.run(["gh", "workflow", "run", WORKFLOW]).returncode


if __name__ == "__main__":
    sys.exit(main())
