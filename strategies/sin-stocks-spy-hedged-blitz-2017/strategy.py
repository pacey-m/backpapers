"""Sin stocks hedged against the market.

Paper: Blitz, D. C. and Fabozzi, F. J. (2017), "Sin Stocks Revisited: Resolving
the Sin Stock Anomaly", The Journal of Portfolio Management 44(1), 105-111.
doi:10.3905/jpm.2017.44.1.105

Rules (meta.json "rules"):
1. Universe: long basket of MO, PM, BTI (tobacco); STZ, TAP, BF-B, DEO
   (alcohol); LVS, WYNN, MGM (gambling); LMT, NOC, GD (weapons).
2. At each month-end session, set a weight of +1/13 on each of the 13 sin
   stocks, so the long leg totals +1.0 of NAV.
3. Set a weight of -1.0 on SPY as the market hedge.
4. Total gross exposure is 2.0 and net exposure is 0. Rebalance monthly back to
   these weights, with no signal filter. Skip any stock without a valid price on
   the date and re-spread its weight equally over the stocks that do have prices.

Implementation notes
* "Valid price" means a finite, positive close on the decision date (the last
  row of ``prices``). The long leg is 1/n on each of the n valid stocks.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end; the same target weights are set there.
* Gross exposure sits exactly at the 2.0 limit. To keep floating-point rounding
  of the 1/n weights from pushing it a hair above 2.0, the SPY hedge is
  -min(1.0, 2.0 - long leg sum), i.e. -1.0 up to ~1e-16.
* If no sin stock has a valid price (which the engine's data guarantees should
  not happen), there is nothing to hedge and the portfolio holds nothing.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIN_STOCKS = [
    "MO", "PM", "BTI",            # tobacco
    "STZ", "TAP", "BF-B", "DEO",  # alcohol
    "LVS", "WYNN", "MGM",         # gambling
    "LMT", "NOC", "GD",           # weapons
]
HEDGE = "SPY"
LONG_TOTAL = 1.0
HEDGE_WEIGHT = -1.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = SIN_STOCKS + [HEDGE]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        valid = [
            t for t in SIN_STOCKS
            if t in last.index and math.isfinite(float(last[t])) and float(last[t]) > 0.0
        ]
        if not valid:
            return {}
        w = LONG_TOTAL / len(valid)
        out = {t: float(w) for t in valid}
        long_sum = math.fsum(out.values())
        out[HEDGE] = -min(-HEDGE_WEIGHT, MAX_GROSS - long_sum)
        return out
