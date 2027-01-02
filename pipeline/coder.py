"""Stage 3, code: meta.json -> strategy.py (Claude, prompt in prompts/code.md).

The code is written to a work folder ``<staging>/<id>/`` next to the meta.json
draft and checked with the validation gate (engine.validate, run in a child
process with a timeout and without secrets in its environment, because it
imports the generated code). On failure, the failing check details are sent back
for up to CODE_REPAIR_ROUNDS repair rounds (pipeline/README.md).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from engine import config
from pipeline import settings
from pipeline.extract import fill
from pipeline.llm import LLM, ParseError, extract_python
from pipeline.store import write_text

Validator = Callable[[Path], dict]
EXAMPLE_IDS = ("gtaa-faber-2007", "vol-managed-moreira-2017")


@dataclass
class CodeResult:
    """Outcome of the code stage."""

    passed: bool
    code: str | None
    report: dict | None
    attempts: int
    first_try_passed: bool
    reason: str = ""
    history: list[list[str]] = field(default_factory=list)   # problems of each failed attempt


# --------------------------------------------------------------------------- #
# prompts
# --------------------------------------------------------------------------- #
def validator_rules() -> str:
    """Section 3 of docs/ADDING_A_STRATEGY.md (the validator table), so the prompt stays in sync."""
    doc = (config.ROOT / "docs" / "ADDING_A_STRATEGY.md").read_text(encoding="utf-8")
    m = re.search(r"## 3\.[^\n]*\n(.*?)\n## 4\.", doc, re.S)
    return (m.group(1) if m else doc).strip()


def examples() -> str:
    """Two hand-written strategies (meta.json + strategy.py) as examples."""
    out = []
    for sid in EXAMPLE_IDS:
        d = config.STRATEGIES_DIR / sid
        out.append(f"## {sid}\n\nmeta.json:\n```json\n{(d / 'meta.json').read_text(encoding='utf-8').strip()}\n```\n\n"
                   f"strategy.py:\n```python\n{(d / 'strategy.py').read_text(encoding='utf-8').strip()}\n```")
    return "\n\n".join(out)


def system_prompt() -> str:
    """prompts/code.md with the interface, validator rules and examples filled in."""
    import numpy as np
    import pandas as pd

    return fill((settings.PROMPTS_DIR / "code.md").read_text(encoding="utf-8"),
                INTERFACE=(config.ROOT / "engine" / "interface.py").read_text(encoding="utf-8").strip(),
                VALIDATOR_RULES=validator_rules(), EXAMPLES=examples(), OOS_START=config.OOS_START,
                DATA_START=config.DATA_START, MAX_GROSS=f"{config.MAX_GROSS_LEVERAGE:g}",
                PANDAS_VERSION=pd.__version__, NUMPY_VERSION=np.__version__)


def user_prompt(meta: dict, notes: str) -> str:
    """The strategy to implement."""
    parts = ["# meta.json", "```json", json.dumps(meta, indent=2, ensure_ascii=False), "```", ""]
    if notes:
        parts += ["# Notes from the extraction step", notes, ""]
    parts.append("Write strategy.py for this meta.json.")
    return "\n".join(parts)


def repair_prompt(meta: dict, notes: str, code: str, problems: list[str]) -> str:
    """Send the failing checks back (stateless: meta and previous code are repeated)."""
    return "\n".join([
        user_prompt(meta, notes), "",
        "# Your previous strategy.py", "```python", code.rstrip(), "```", "",
        "# It failed these validation checks", *[f"- {p}" for p in problems], "",
        "Fix every problem without changing what the strategy does, and reply with the complete "
        "corrected strategy.py in one ```python block.",
    ])


# --------------------------------------------------------------------------- #
# validation in a child process
# --------------------------------------------------------------------------- #
def safe_env() -> dict[str, str]:
    """Environment without secrets, for child processes that run generated code."""
    env = {k: v for k, v in os.environ.items() if k not in settings.SECRET_ENV_VARS}
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def validate_subprocess(folder: Path, timeout: float = settings.VALIDATE_TIMEOUT_S + settings.MAX_BACKTEST_S) -> dict:
    """``python -m pipeline.check_code <folder>`` (validation and speed) in a child process. Never raises."""
    def failed(detail: str) -> dict:
        return {"passed": False, "checks": [{"name": "validation", "passed": False, "detail": detail}]}

    try:
        proc = subprocess.run([sys.executable, "-m", "pipeline.check_code", str(folder)],
                              cwd=str(config.ROOT), capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout, env=safe_env())
    except subprocess.TimeoutExpired:
        return failed(f"validation did not finish within {timeout:.0f} s; weights() is too slow or never returns")
    out = proc.stdout.strip()
    try:
        report = json.loads(out[out.index("{"):]) if "{" in out else None
    except (ValueError, json.JSONDecodeError):
        report = None
    if not isinstance(report, dict) or "checks" not in report:
        return failed(f"validation crashed (exit {proc.returncode}): {(proc.stderr or out).strip()[-600:]}")
    return report


def _timed_out(problems: list[str]) -> bool:
    """True if a validation failed because it did not finish in time."""
    return any("did not finish within" in p for p in problems)


def problems_of(report: dict) -> list[str]:
    """Failing check details, without the 'skipped' ones (fix the first failure first)."""
    return [f"{c['name']}: {c['detail']}" for c in report.get("checks", [])
            if not c.get("passed") and not str(c.get("detail", "")).startswith("skipped")]


# --------------------------------------------------------------------------- #
# the stage
# --------------------------------------------------------------------------- #
def run(meta: dict, notes: str, llm: LLM, folder: Path, validator: Validator = validate_subprocess,
        rounds: int = settings.CODE_REPAIR_ROUNDS) -> CodeResult:
    """Write ``folder/strategy.py`` (meta.json must already be there) and validate it, with repairs."""
    system = system_prompt()
    code, problems, history = None, [], []
    for attempt in range(1, rounds + 2):
        prompt = user_prompt(meta, notes) if code is None else repair_prompt(meta, notes, code, problems)
        answer = llm(system, prompt)
        if answer.strip().upper().startswith("IMPOSSIBLE"):
            return CodeResult(False, code, None, attempt, False,
                              reason="the coding step said the rules cannot be implemented: "
                                     + answer.strip().split(":", 1)[-1].strip()[:400], history=history)
        try:
            new_code = extract_python(answer)
        except ParseError as exc:
            problems = [f"{exc}. Reply with the complete strategy.py in one ```python block."]
            history.append(problems)
            continue
        code = new_code
        write_text(folder / "strategy.py", code)
        report = validator(folder)
        if report.get("passed"):
            return CodeResult(True, code, report, attempt, attempt == 1, history=history)
        problems = problems_of(report) or ["validation failed without details"]
        history.append(problems)
        # Two timeouts in a row: more repairs rarely help and each costs VALIDATE_TIMEOUT_S
        # (2026-12-17: four timeouts took 3 hours of a scheduled run for one paper).
        if len(history) >= 2 and all(_timed_out(h) for h in history[-2:]):
            break
    return CodeResult(False, code, report if code else None, attempt, False,
                      reason="validation still failing after repairs: " + " | ".join(problems)[:600],
                      history=history)
