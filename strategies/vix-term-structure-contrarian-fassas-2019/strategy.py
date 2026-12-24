"""Contrarian SPY timing from the VIX term structure.

Paper: Fassas, A. and Hourvouliades, N. L. (2019), "VIX Futures as a Market
Timing Indicator", Journal of Risk and Financial Management 12(3), 113.
doi:10.3390/jrfm12030113

Rules (meta.json "rules"):
1. Each session, compute the ratio r = ^VIX close / ^VIX3M close. This is a
   proxy for the slope of the VIX futures term structure: r > 1 means
   backwardation (inverted), r < 1 means contango.
2. Entry: when flat and r > 1.00, set the SPY target weight to +1.0 (the fill
   is at the next session's close, per the engine).
3. Exit: when long and r < 0.95, set the SPY weight to 0 (cash). Cash earns
   nothing.
4. While long and r is between 0.95 and 1.00 (or while flat and r <= 1.00),
   return no change.
5. Never short. The weight of ^VIX and ^VIX3M is always 0.
6. The strategy is expected to be out of the market most of the time (roughly
   85-90% of sessions), because backwardation is infrequent.

Implementation notes
* The engine aligns all universe tickers on NYSE sessions with no gaps, so the
  three series are already on common dates. As a guard, if the latest ^VIX or
  ^VIX3M close is missing or not positive, the strategy returns no change.
* State (long or flat) is read from ctx.holdings: long means a positive SPY
  weight is held.
* ^VIX and ^VIX3M are signal-only; they are never given a weight (omitted
  tickers get 0).
* Signals use daily closes only; only the latest row is needed, so lookback is
  small.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_RATIO = 1.00
EXIT_RATIO = 0.95
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX", "^VIX3M"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        vix = float(prices["^VIX"].iloc[-1])
        vix3m = float(prices["^VIX3M"].iloc[-1])
        if not (math.isfinite(vix) and math.isfinite(vix3m)) or vix3m <= 0.0:
            return None
        ratio = vix / vix3m

        is_long = ctx.holdings.get("SPY", 0.0) > 0.0
        if not is_long and ratio > ENTRY_RATIO:
            return {"SPY": LONG_WEIGHT}
        if is_long and ratio < EXIT_RATIO:
            return {"SPY": 0.0}
        return None
