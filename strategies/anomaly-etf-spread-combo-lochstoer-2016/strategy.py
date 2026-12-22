"""Anomaly factor ETF spread combination.

Paper: Lochstoer, L. A. and Tetlock, P. C., "What Drives Anomaly Returns?",
The Journal of Finance. doi:10.1111/jofi.12876

Rules (meta.json "rules"):
1. Define four spreads using daily adjusted closes: size = IWM minus SPY;
   value = IWD minus IWF; momentum = MTUM minus SPY; quality = QUAL minus SPY.
2. On the last session of each month, compute each spread's daily return series
   as the return of its long leg minus the return of its short leg, over the
   previous 252 sessions, and take the standard deviation of that series.
3. Spread weight w_i = (1/vol_i) / sum_j(1/vol_j) * 0.9, so the four spread
   weights sum to 0.9.
4. For each spread, hold +w_i in the long leg and -w_i in the short leg. Sum the
   ETF weights across spreads, so SPY and IWF can net out. Gross exposure is at
   most 1.8.
5. No cash interest is earned. Hold the target weights until the next month-end.
   The strategy is always invested in the long-short book, with no
   out-of-market periods.

Implementation notes
* The volatility window holds the last 252 daily simple-return differences, up
  to and including the decision date. This needs 253 closes, so lookback = 253.
* With fewer than 253 rows, or if any spread volatility is zero or not finite,
  the decision is skipped (return None, keep current positions).
* The standard deviation is the sample standard deviation (ddof=1). The
  normalisation in rule 3 cancels any constant scale, so the choice of ddof
  does not change the weights.
* The engine's forced first decision is not a month-end. The rules are applied
  there in the same way, using the latest 252 returns.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
TOTAL_SPREAD_WEIGHT = 0.9
SPREADS = {
    "size": ("IWM", "SPY"),
    "value": ("IWD", "IWF"),
    "momentum": ("MTUM", "SPY"),
    "quality": ("QUAL", "SPY"),
}


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "IWD", "IWF", "MTUM", "QUAL"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW + 1:
            return None
        rets = prices.iloc[-(WINDOW + 1):].pct_change().iloc[1:]

        inv_vol: dict[str, float] = {}
        for name, (long_leg, short_leg) in SPREADS.items():
            vol = float((rets[long_leg] - rets[short_leg]).std(ddof=1))
            if not math.isfinite(vol) or vol <= 0.0:
                return None
            inv_vol[name] = 1.0 / vol

        total = sum(inv_vol.values())
        out = {t: 0.0 for t in self.universe}
        for name, (long_leg, short_leg) in SPREADS.items():
            w = inv_vol[name] / total * TOTAL_SPREAD_WEIGHT
            out[long_leg] += w
            out[short_leg] -= w
        return {t: float(w) for t, w in out.items()}
