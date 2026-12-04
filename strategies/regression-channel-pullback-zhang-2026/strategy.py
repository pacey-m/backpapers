"""Rising regression channel bought at its lower band.

Paper: Zhang, H. (2026), "Testing the Premises Behind Popular Technical-Analysis
Scripts under Pre-Registration", arXiv:2612.02302.

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, IWM, NVDA, AAPL, MSFT, AMZN, GOOGL, META, TSLA, AVGO.
   Use daily adjusted closes.
2. On every session t, for each name, take its last 20 adjusted closes up to
   and including t.
3. Regress the natural log of those 20 closes on a time index 0..19 by ordinary
   least squares. Record the slope and the R-squared.
4. Compute the range position rsv20 = (close_t - min of the 20 closes) /
   (max of the 20 closes - min of the 20 closes). If max equals min, the name
   does not qualify.
5. A name qualifies on session t if all three conditions hold: slope > 0,
   R-squared > 0.5, and rsv20 < 0.33.
6. Target weights: each qualifying name gets 1/N of NAV, where N is the number
   of qualifying names that session. Non-qualifying names get 0. If no name
   qualifies, hold 100% cash, which earns nothing.
7. Recompute the targets every session, so each position is held for one
   session unless the name qualifies again. The strategy is long-only and its
   gross exposure never exceeds 1.

Implementation notes
* The 20 closes are the last 20 rows of the window. If any of them is NaN or
  not positive (log undefined), the name does not qualify, as does a name with
  fewer than 20 rows.
* R-squared = 1 - SS_res / SS_tot on the log closes; if SS_tot is 0 the name
  does not qualify.
* The full weight vector (zeros for non-qualifying names) is returned every
  session; there is no "no change" path.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 20
MIN_R2 = 0.5
MAX_RSV = 0.33


def _qualifies(closes: np.ndarray) -> bool:
    if len(closes) < WINDOW:
        return False
    if not np.all(np.isfinite(closes)) or np.any(closes <= 0.0):
        return False
    hi = float(closes.max())
    lo = float(closes.min())
    if hi == lo:
        return False
    rsv = (float(closes[-1]) - lo) / (hi - lo)

    y = np.log(closes)
    x = np.arange(WINDOW, dtype=float)
    x_c = x - x.mean()
    y_c = y - y.mean()
    ss_tot = float((y_c ** 2).sum())
    if ss_tot <= 0.0:
        return False
    slope = float((x_c * y_c).sum() / (x_c ** 2).sum())
    resid = y_c - slope * x_c
    r2 = 1.0 - float((resid ** 2).sum()) / ss_tot

    return slope > 0.0 and r2 > MIN_R2 and rsv < MAX_RSV


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "IWM", "NVDA", "AAPL", "MSFT",
                "AMZN", "GOOGL", "META", "TSLA", "AVGO"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        qualifying = [
            t for t in self.universe
            if _qualifies(prices[t].iloc[-WINDOW:].to_numpy(dtype=float))
        ]
        w = 1.0 / len(qualifying) if qualifying else 0.0
        return {t: (w if t in qualifying else 0.0) for t in self.universe}
