"""``python -m pipeline.check_code <folder>``: the engine's validation, then the whole backtest against the clock.

Runs in a child process without secrets (coder.validate_subprocess) and prints the validation report as
JSON, with one more check, ``speed``. The daily run stops a strategy after config.STRATEGY_TIMEOUT_S; one
that needs nearly that long is stopped on a slower machine, and its live record stands still. So a new one
must finish in settings.MAX_BACKTEST_S, and a slow one goes back to the coding step (2027-01-02).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from engine import backtest as bt
from engine import library
from engine.data import load_market
from engine.loader import load_entry, load_strategy_class
from engine.validate import validate_folder
from pipeline import settings


def speed(folder: Path, limit: float = settings.MAX_BACKTEST_S) -> dict:
    """The ``speed`` check of a strategy that passed validation. Any other error is the publish gate's to report."""
    cls = load_strategy_class(load_entry(folder.resolve()))
    tickers = list(cls.universe)
    market = load_market(tickers, with_factors=False, intraday_tickers=tickers if cls.rebalance == "I" else None)
    try:
        with library._time_limit(limit):
            bt.run_backtest(cls(), market)
    except (TimeoutError, bt.StrategyError) as exc:
        if "still running after" in str(exc):
            return {"name": "speed", "passed": False, "detail": (
                f"the whole backtest did not finish within {limit / 60:.0f} minutes. weights() does too much at each "
                "decision: return early when nothing can change, cut the window to the rows needed, and work on "
                "numpy arrays (to_numpy, reduceat) instead of pandas groupby, apply or loops over rows")}
    return {"name": "speed", "passed": True, "detail": f"the whole backtest takes less than {limit / 60:.0f} minutes"}


def main(folder: Path) -> int:
    report = validate_folder(folder)
    if report["passed"] and (folder / "strategy.py").exists():
        check = speed(folder)
        report = {"passed": check["passed"], "checks": [*report["checks"], check]}
    print(json.dumps(report))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
