"""Overnight long, intraday short in small-cap growth stocks (IWO).

Paper: Faria, F. A. de (2026), "Night Shift: Overnight Drift Anomaly in
Small-Cap ETFs". doi:10.5281/zenodo.20085878

Rules (meta.json "rules"):
1. Trade only IWO, on every NYSE session, with no signal or filter.
2. Overnight leg: one minute before each close (decision time close-1), set the
   IWO weight to +1.0 of NAV, so the order fills at the close and the long
   position is held overnight (100% size is our choice).
3. Intraday leg: at each close (decision time close), set the IWO weight to -1.0
   of NAV, so the order fills at the next session's open and the short is held
   until the next closing fill turns it long again (100% size is our choice).

Implementation notes
* The target depends only on which decision this is (ctx.is_close), so no price
  history is needed and lookback is a single 1-minute bar.
* Both decision times are relative to the close, so early-close sessions are
  handled like any other.
* A weight is returned at every decision (never "no change"), as each one
  reverses the position.
* This is the paper's market-neutral baseline (variant V2): no VIX filter and no
  volatility-dependent sizing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "IWO"
OVERNIGHT_WEIGHT = 1.0
INTRADAY_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["IWO"]
    rebalance = "I"
    decision_times = ["close-1", "close"]
    bar = "1Min"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # "close" fills at the next open (short for the day);
        # "close-1" fills at today's close (long overnight).
        return {TICKER: INTRADAY_WEIGHT if ctx.is_close else OVERNIGHT_WEIGHT}
