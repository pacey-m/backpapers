"""One-percent filter rule on multi-asset futures.

Paper: Fama, E. F. and Blume, M. E. (1966), "Filter Rules and Stock-Market
Trading", The Journal of Business 39(1), 226-241. doi:10.1086/294849

Rules (meta.json "rules"):
1. Trade 15 futures: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F,
   LE=F, 6E=F, 6J=F, 6B=F and 6A=F, each using its back-adjusted daily
   settlement prices. The filter size is 1% for every market.
2. On each session, rebuild each market's state by stepping through all of its
   available closes in the history window, oldest first, up to and including the
   decision date. Missing values are skipped.
3. Before the first signal the state is flat. Track the highest and lowest close
   seen since the start of the window. The state becomes long on the first close
   that is at least 1% above the lowest close so far (close >= low x 1.01). It
   becomes short on the first close that is at least 1% below the highest close
   so far (close <= high x 0.99). Whichever happens first applies.
4. While long, track the highest close since the long state began, including the
   signal day. When a close is at least 1% below that high (close <= high x
   0.99), switch directly to short and start tracking the lowest close from that
   day.
5. While short, track the lowest close since the short state began, including the
   signal day. When a close is at least 1% above that low (close >= low x 1.01),
   switch directly to long and start tracking the highest close from that day.
6. Target weight for each market: +1/15 of NAV if long, -1/15 if short, 0 if
   still flat. Gross notional exposure is therefore at most 100% of NAV. A market
   without data keeps weight 0, and its share is not redistributed.
7. Return these target weights every session. Positions are rebalanced daily to
   equal notional weights, with trades executed at the next session's close.

Implementation notes
* lookback = 700 sessions (meta: "a rolling history window of about 700
  sessions"). The state is rebuilt from that window on every call and starts flat
  at its first row, so nothing is stored between calls.
* Each market is processed on its own valid closes: NaN and non-positive prices
  are skipped. A market with fewer than 2 valid closes gets weight 0. If a market
  has no price on the decision date, its state as of the last valid close is used.
* While flat, the running high and low include the current close before the
  triggers are tested; the long trigger is tested first.
* Comparisons are inclusive, with a 1e-12 tolerance for floating point.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = [
    "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F",
    "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F", "6B=F", "6A=F",
]
FILTER = 0.01
TOLERANCE = 1e-12
SLICE = 1.0 / len(MARKETS)

LONG = 1
SHORT = -1
FLAT = 0


def filter_state(closes: list[float]) -> int:
    """Step through the closes, oldest first, and return the final state."""
    up_trigger = 1.0 + FILTER - TOLERANCE
    down_trigger = 1.0 - FILTER + TOLERANCE
    state = FLAT
    high = closes[0]
    low = closes[0]
    for close in closes[1:]:
        if state == FLAT:
            high = max(high, close)
            low = min(low, close)
            if close / low >= up_trigger:
                state = LONG
                high = close
            elif close / high <= down_trigger:
                state = SHORT
                low = close
        elif state == LONG:
            high = max(high, close)
            if close / high <= down_trigger:
                state = SHORT
                low = close
        else:
            low = min(low, close)
            if close / low >= up_trigger:
                state = LONG
                high = close
    return state


class Strategy(BaseStrategy):
    universe = list(MARKETS)
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets: dict[str, float] = {}
        for ticker in self.universe:
            closes = [
                value
                for value in prices[ticker].to_numpy(dtype=float).tolist()
                if math.isfinite(value) and value > 0.0
            ]
            if len(closes) < 2:
                targets[ticker] = 0.0
            else:
                targets[ticker] = float(filter_state(closes) * SLICE)
        return targets
