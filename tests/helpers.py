"""Synthetic data builders shared by the tests (no network)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from engine import calendar as cal
from engine.data import MarketData, make_market


def synth_prices(tickers=("A", "B"), start="2016-06-01", end="2018-12-31", seed=0,
                 daily_returns: dict[str, float] | None = None) -> pd.DataFrame:
    """Prices on real NYSE sessions. Random walk, or constant daily returns if given."""
    idx = cal.sessions(start, end)
    if daily_returns is not None:
        r = np.column_stack([np.full(len(idx), daily_returns[t]) for t in tickers])
    else:
        rng = np.random.default_rng(seed)
        r = rng.normal(0.0004, 0.01, (len(idx), len(tickers)))
    r[0] = 0.0
    return pd.DataFrame(100.0 * np.cumprod(1.0 + r, axis=0), index=idx, columns=list(tickers))


def synth_market(tickers=("A", "B"), start="2016-06-01", end="2018-12-31", seed=0, rf=0.0,
                 daily_returns=None, factors=False) -> MarketData:
    """MarketData with synthetic prices; optional synthetic Fama-French factors."""
    px = synth_prices(tickers, start, end, seed, daily_returns)
    ff = None
    if factors:
        rng = np.random.default_rng(seed + 1)
        cols = ["Mkt-RF", "SMB", "HML", "RMW", "CMA", "MOM"]
        ff = pd.DataFrame(rng.normal(0, 0.01, (len(px), 6)), index=px.index, columns=cols)
        ff["RF"] = rf
    return make_market(px, rf, ff)


def valid_meta(sid: str, instruments: list[str], rebalance: str = "M", status: str = "active",
               is_benchmark: bool = False) -> dict:
    """A meta.json dict that passes schemas/meta.schema.json."""
    return {
        "id": sid, "name": f"Test {sid}", "status": status,
        "status_reason": None if status == "active" else "Test reason.",
        "origin": "hand-coded", "verified": False, "is_benchmark": is_benchmark,
        "category": "benchmark" if is_benchmark else "other", "asset_class": ["equity"],
        "instruments": instruments, "rebalance": rebalance, "summary": "Test strategy.",
        "rationale": "Test.", "rules": ["Test rule."],
        "paper": None if is_benchmark else {
            "title": "A Test Paper", "authors": ["Someone"], "year": 2010, "url": "https://example.org",
            "sample_end": 2008, "reported": {"sharpe": 0.8}, "citation_verified": False},
        "replication": {"confidence": "high", "deviations": [], "data_needed": [], "free_data": True},
        "cost_bps": None, "added": "2026-11-20",
    }


def write_strategy(root: Path, sid: str, code: str | None, meta: dict) -> Path:
    """Create strategies-style folder root/sid with meta.json and (optionally) strategy.py."""
    d = Path(root) / sid
    d.mkdir(parents=True, exist_ok=True)
    (d / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    if code is not None:
        (d / "strategy.py").write_text(code, encoding="utf-8")
    return d


HEADER = (
    "from __future__ import annotations\n"
    "import math\n"
    "import numpy as np\n"
    "import pandas as pd\n"
    "from engine.interface import BaseStrategy, Context\n\n"
)


def strategy_code(universe: list[str], body: str, rebalance: str = "M", lookback: int = 5,
                  extra: str = "") -> str:
    """Source of a strategy.py whose weights() is ``body`` (indented 8 spaces)."""
    return (HEADER + extra +
            f"class Strategy(BaseStrategy):\n"
            f"    universe = {universe!r}\n"
            f"    rebalance = {rebalance!r}\n"
            f"    lookback = {lookback}\n\n"
            f"    def weights(self, prices, ctx):\n"
            + "".join(f"        {line}\n" for line in body.strip().splitlines()))
