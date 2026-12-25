"""Recency-weighted regression timing across futures markets.

Paper: Hsieh, H.-H., Hodnett, K. and Van Rensburg, P. (2012), "Application Of
Tactical Style Allocation For Global Equity Portfolios", International Business &
Economics Research Journal 11(7). doi:10.19030/iber.v11i7.7061

Rules (meta.json "rules"):
1. Markets: ES=F, ZN=F, GC=F, CL=F, HG=F, ZC=F, 6E=F and 6J=F (front contracts,
   back-adjusted prices; only returns and price ratios are used). Decide on the
   last session of each month.
2. For each market, take the month-end closes P (the close on the last session of
   each calendar month, including the decision date t). Define the trailing
   three-month return at month s as x(s) = P(s)/P(s-3) - 1, and the following
   one-month return as y(s) = P(s+1)/P(s) - 1.
3. Estimation sample: the 24 most recent completed pairs (x(s), y(s)), for
   s = t-24 through t-1. This requires 28 consecutive month-end closes (t-27
   through t).
4. Weight each pair by 0.5^((t-1-s)/12), so the newest pair has weight 1 and the
   weight halves every 12 months.
5. Fit y = a + b*x by weighted least squares with those weights:
   b = sum(w*(x - xbar)*(y - ybar)) / sum(w*(x - xbar)^2), a = ybar - b*xbar,
   where xbar and ybar are the weighted means.
6. Forecast for next month: f = a + b*x(t). The direction is +1 (long) if f > 0,
   -1 (short) if f < 0, and 0 if f is exactly zero.
7. Volatility: the sample standard deviation of the last 63 daily simple returns
   up to and including the decision date.
8. Weight of market i = direction(i) * (1/vol(i)) / sum of (1/vol(j)) over all
   eligible markets. Gross notional exposure is therefore 100% of NAV (less only
   if a forecast is exactly zero). There is no other leverage, cap or volatility
   target.
9. A market is eligible only if it has the 28 month-end closes and 63 daily
   returns needed, and its volatility is positive and finite. Ineligible markets
   get zero weight and are left out of the inverse-volatility sum.
10. Positions are held until the next month-end decision.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window. The engine's forced initial decision is not a month-end; there the
  latest close stands in for P(t).
* A market with a zero or negative month-end close among those used as a
  denominator (t-27 through t-1) is ineligible.
* Daily returns are computed on each market's non-NaN closes.
* If the weighted variance of x is zero, no forecast exists: the direction is 0
  (zero weight), while the market stays in the inverse-volatility sum.
* lookback = 620 sessions covers the 28 month-ends.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = ["ES=F", "ZN=F", "GC=F", "CL=F", "HG=F", "ZC=F", "6E=F", "6J=F"]
SIGNAL_MONTHS = 3
SAMPLE_PAIRS = 24
HALF_LIFE_MONTHS = 12.0
MONTH_ENDS = SAMPLE_PAIRS + SIGNAL_MONTHS + 1
VOL_DAYS = 63


def direction(p: np.ndarray) -> float:
    """Sign of the weighted-regression forecast from 28 month-end closes."""
    # p[0] is month t-27 and p[-1] is month t; s runs from t-24 to t-1.
    x = p[SIGNAL_MONTHS:-1] / p[:SAMPLE_PAIRS] - 1.0
    y = p[SIGNAL_MONTHS + 1:] / p[SIGNAL_MONTHS:-1] - 1.0
    age = np.arange(SAMPLE_PAIRS - 1, -1, -1)  # t-1-s: 23 (oldest) to 0 (newest)
    w = 0.5 ** (age / HALF_LIFE_MONTHS)
    xbar = float(np.sum(w * x) / np.sum(w))
    ybar = float(np.sum(w * y) / np.sum(w))
    sxx = float(np.sum(w * (x - xbar) ** 2))
    if sxx <= 0.0:
        return 0.0
    b = float(np.sum(w * (x - xbar) * (y - ybar))) / sxx
    a = ybar - b * xbar
    x_now = float(p[-1] / p[-1 - SIGNAL_MONTHS] - 1.0)
    forecast = a + b * x_now
    return float(np.sign(forecast))


class Strategy(BaseStrategy):
    universe = list(MARKETS)
    rebalance = "M"
    lookback = 620

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        directions: dict[str, float] = {}
        inverse_vols: dict[str, float] = {}
        for ticker in self.universe:
            p = month_end[ticker].iloc[-MONTH_ENDS:].to_numpy(dtype=float)
            if len(p) < MONTH_ENDS or not np.isfinite(p).all() or not (p[:-1] > 0.0).all():
                continue
            returns = prices[ticker].dropna().pct_change().iloc[-VOL_DAYS:].dropna()
            if len(returns) < VOL_DAYS:
                continue
            vol = float(returns.std(ddof=1))
            if not math.isfinite(vol) or vol <= 0.0:
                continue
            directions[ticker] = direction(p)
            inverse_vols[ticker] = 1.0 / vol

        total = sum(inverse_vols.values())
        target = {ticker: 0.0 for ticker in self.universe}
        for ticker, inverse_vol in inverse_vols.items():
            target[ticker] = float(directions[ticker] * inverse_vol / total)
        return target
