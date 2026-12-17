"""Implied-volatility tiered risk control on SPY.

Paper: 都继成 (2026), "An Analysis of Option Trading Risk Control and Iterative
System Construction From the Perspective of Implied Volatility", Academic
Journal of Finance and Accounting. doi:10.54691/k4k32294

Rules (meta.json "rules"):
1. Each trading day, take the last 252 sessions of ^VIX closes, including today's.
2. Compute the percentile rank p of today's VIX close within those 252 values,
   as the fraction of values less than or equal to today's.
3. Tier 1 (low risk, p < 0.50): target weight in SPY = 1.0.
4. Tier 2 (elevated risk, 0.50 <= p < 0.80): target weight in SPY = 0.5.
5. Tier 3 (high risk, p >= 0.80): target weight in SPY = 0.0, so the portfolio
   is all cash.
6. The remainder of the capital is held in cash, which earns nothing. The
   weight of ^VIX is always 0.
7. Expected exposure: fully out roughly 20% of the time and half invested
   roughly 30% of the time.
8. If fewer than 252 sessions of VIX history are available, hold no position.

Implementation notes
* ^VIX closes are forward-filled in case of a missing value; the percentile
  uses the last 252 non-missing (filled) values including today's.
* "Target weight" is read as the tier's exposure: when the tier is unchanged
  from the position held, the strategy returns None (no trade), so SPY is not
  rebalanced every day just because its weight drifted. The tier currently
  held is read from ctx.holdings: no SPY = 0.0, weight above 0.75 = 1.0,
  otherwise 0.5 (a drifting 50% slice cannot reach 0.75 without SPY doubling).
  When the tier changes, SPY is traded back to exactly the tier's weight.
* lookback = 260 sessions, enough for 252 VIX closes.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
LOW_CUT = 0.50
HIGH_CUT = 0.80
FULL = 1.0
HALF = 0.5
FLAT = 0.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        vix = prices["^VIX"].ffill().dropna()
        if len(vix) < WINDOW:
            return {"SPY": FLAT, "^VIX": 0.0}

        window = vix.iloc[-WINDOW:]
        today = float(window.iloc[-1])
        p = float((window <= today).mean())

        if p < LOW_CUT:
            target = FULL
        elif p < HIGH_CUT:
            target = HALF
        else:
            target = FLAT

        held = float(ctx.holdings.get("SPY", 0.0))
        if held == 0.0:
            current = FLAT
        elif held > 0.75:
            current = FULL
        else:
            current = HALF

        if target == current:
            return None
        return {"SPY": target, "^VIX": 0.0}
