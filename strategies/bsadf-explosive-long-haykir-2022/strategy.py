"""Hold cryptocurrencies while flagged as explosive (BSADF).

Paper: Haykir, O. and Yagli, I. (2022), "Speculative bubbles and herding in
cryptocurrencies", Financial Innovation 8, 78. doi:10.1186/s40854-022-00383-0

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, XRP-USD, LTC-USD, XLM-USD, TRX-USD, DOGE-USD,
   ADA-USD. Each coin has a slice of 1/8 of NAV.
2. Every day (UTC close) and for each coin, take the natural log of the closing
   price over the last 40 days.
3. For every start point inside that 40-day window that leaves at least 15
   observations up to today, run an ADF regression without lagged differences:
   diff(y_t) = a + d*y_{t-1} + e. Take the t-statistic of d. The BSADF
   statistic is the maximum of these t-statistics.
4. A coin is 'explosive' when its BSADF statistic is above 1.5, an approximate
   critical value assumed by us.
5. Target weight is +1/8 for each explosive coin and 0 for every other coin.
   The remainder is cash, so total exposure is at most 100% and no shorts are
   used.
6. Because the weights are recomputed every day, a coin is exited the first day
   its statistic falls to 1.5 or below.
7. Expected to be in cash for most of the time (the paper reports bubble days
   of roughly 1-20% of days per coin).

Implementation notes
* "At least 15 observations" is read as at least 15 log prices from the start
  point up to and including today (so start points 0..25 of the 40-day window;
  each sub-sample regression then uses L-1 >= 14 differenced observations).
* The t-statistic is the OLS slope on y_{t-1} (with an intercept) divided by its
  standard error, residual variance with n-2 degrees of freedom. Degenerate
  sub-samples (no variation in y_{t-1}, or a zero residual variance) are skipped.
* A coin with fewer than 40 valid positive prices in the window gets weight 0.
* The full target is returned every day (equal 1/8 slices for explosive coins),
  as the rules state target weights recomputed daily; held coins are therefore
  reset to 1/8 each day.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 40
MIN_OBS = 15
CRITICAL = 1.5
SLICE = 1.0 / 8.0


def _adf_t(y: np.ndarray) -> float | None:
    """t-statistic of d in diff(y) = a + d*y_{t-1} + e; None if degenerate."""
    x = y[:-1]
    dy = np.diff(y)
    n = dy.size
    if n < 3:
        return None
    xc = x - x.mean()
    sxx = float(np.dot(xc, xc))
    if sxx <= 0.0:
        return None
    d = float(np.dot(xc, dy - dy.mean())) / sxx
    a = float(dy.mean()) - d * float(x.mean())
    resid = dy - a - d * x
    s2 = float(np.dot(resid, resid)) / (n - 2)
    if not s2 > 0.0:
        return None
    return d / math.sqrt(s2 / sxx)


def _bsadf(logp: np.ndarray) -> float | None:
    stats = []
    for start in range(0, logp.size - MIN_OBS + 1):
        t = _adf_t(logp[start:])
        if t is not None and math.isfinite(t):
            stats.append(t)
    return max(stats) if stats else None


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD",
        "XLM-USD", "TRX-USD", "DOGE-USD", "ADA-USD",
    ]
    rebalance = "D"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for ticker in self.universe:
            out[ticker] = 0.0
            if ticker not in prices.columns:
                continue
            p = prices[ticker].iloc[-WINDOW:].to_numpy(dtype=float)
            if p.size < WINDOW or not np.all(np.isfinite(p)) or np.any(p <= 0.0):
                continue
            stat = _bsadf(np.log(p))
            if stat is not None and stat > CRITICAL:
                out[ticker] = SLICE
        return out
