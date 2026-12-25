"""Volatility-surprise timing across diversified futures.

Paper: Zakamulin, V. (2014), "Dynamic Asset Allocation Strategies Based on
Unexpected Volatility", The Journal of Alternative Investments 16(4).
doi:10.3905/jai.2014.16.4.037 (citation not verified; implemented from the
abstract, and the cross-futures application is our own extension).

Rules (meta.json "rules"):
1. The portfolio has twelve slices, one per futures market, each with an absolute
   notional weight of 1/12 of NAV (gross exposure at most 1).
2. Rebalance at the last session of each month, using only data up to and
   including that session.
3. For each market separately, compute daily simple returns from its
   front-contract back-adjusted closes.
4. For each calendar month, the realised volatility is the sample standard
   deviation (ddof = 1) of the daily returns dated in that month. A month with
   fewer than 15 valid daily returns is treated as missing. The month ending on
   the decision date counts as month t.
5. Forecast month t's volatility with a first-order autoregression,
   vol(m) = a + b * vol(m-1), fitted by ordinary least squares on the most recent
   24 pairs of consecutive non-missing months with m no later than t-1. Use fewer
   pairs if fewer are available, but at least 12.
6. Expected volatility for month t is a + b * vol(t-1). Unexpected volatility is
   vol(t) minus this expected value.
7. If unexpected volatility is zero or negative, set the market's weight to +1/12
   (long). If it is positive, set it to -1/12 (short).
8. If vol(t) or vol(t-1) is missing, or fewer than 12 regression pairs exist, set
   that market's weight to 0. Its slice is not redistributed to other markets.
9. Hold the positions until the next month-end.

Implementation notes
* Returns are computed on each market's own non-missing closes; non-finite
  returns are dropped.
* The first calendar month in the history window is always dropped, because it
  may be partial.
* Monthly volatilities are placed on an unbroken calendar-month index, so a
  regression pair is valid only for two adjacent, non-missing months. The pair
  ending at month t is never used in the fit.
* A regressor with zero variance gives a weight of 0.
* The engine's forced first decision is not a month-end; there, month t is the
  current month up to the decision date (subject to the same 15-return minimum).
* lookback = 600 sessions covers the dropped first month, the 25 months needed
  for 24 pairs and month t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 12.0
MIN_RETURNS = 15
MAX_PAIRS = 24
MIN_PAIRS = 12


class Strategy(BaseStrategy):
    universe = [
        "ZN=F",
        "GC=F",
        "SI=F",
        "HG=F",
        "CL=F",
        "NG=F",
        "ZC=F",
        "ZS=F",
        "ZW=F",
        "6E=F",
        "6J=F",
        "6A=F",
    ]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        first_month = prices.index[0].to_period("M")
        current_month = ctx.date.to_period("M")
        months = pd.period_range(first_month + 1, current_month, freq="M")
        return {t: self._position(prices[t], months) for t in self.universe}

    def _position(self, closes: pd.Series, months: pd.PeriodIndex) -> float:
        if len(months) < 2:
            return 0.0

        series = closes.dropna()
        returns = series / series.shift(1) - 1.0
        returns = returns[np.isfinite(returns)]

        stats = returns.groupby(returns.index.to_period("M")).agg(["std", "count"])
        vol = stats["std"].where(stats["count"] >= MIN_RETURNS).reindex(months)

        vol_now = float(vol.iloc[-1])
        vol_prev = float(vol.iloc[-2])
        if not (np.isfinite(vol_now) and np.isfinite(vol_prev)):
            return 0.0

        # Drop the last row so that the pair ending at month t is not fitted.
        pairs = pd.DataFrame({"x": vol.shift(1), "y": vol}).iloc[:-1].dropna()
        pairs = pairs.iloc[-MAX_PAIRS:]
        if len(pairs) < MIN_PAIRS:
            return 0.0

        x = pairs["x"].to_numpy(dtype=float)
        y = pairs["y"].to_numpy(dtype=float)
        if np.ptp(x) <= 0.0:
            return 0.0
        dx = x - x.mean()
        slope = float((dx * (y - y.mean())).sum() / (dx ** 2).sum())
        intercept = float(y.mean() - slope * x.mean())

        surprise = vol_now - (intercept + slope * vol_prev)
        return SLICE if surprise <= 0.0 else -SLICE
