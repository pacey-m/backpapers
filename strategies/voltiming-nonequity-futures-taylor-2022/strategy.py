"""Volatility-timing overlay on non-equity futures.

Paper: Taylor, N. J. (2022), "The Determinants of Volatility Timing Performance",
Journal of Financial Econometrics. doi:10.1093/jjfinec/nbac002

Rules (meta.json "rules"):
1. Markets: ZN=F, GC=F, CL=F, 6E=F, ZC=F and HG=F. Each is treated separately and
   given an equal one-sixth share of the portfolio. Decisions are made on the
   last session of each month.
2. For each market, compute daily simple returns from the back-adjusted closes.
   For each calendar month, the realised variance is the mean of the squared
   daily returns dated in that month (no mean subtracted). The current month,
   ending on the decision date, counts as a complete month.
3. Only months with at least 15 daily returns and a realised variance above zero
   are valid. Take the most recent 24 valid months up to and including the
   current one, or all valid months if fewer are available, with a minimum of 12.
4. Timing multiplier m = (1 / RV of the current month) divided by the arithmetic
   mean of (1 / RV) over those months, so that a typical multiplier is about 1.
   Cap m at 3; it cannot be negative.
5. The static position has a multiplier of 1. The target weight of the market is
   the timed position minus the static one: (m - 1) / 6. It is positive (long)
   after unusually calm months and negative (short) otherwise, and lies between
   -1/6 and +1/3.
6. If a market has fewer than 12 valid months, or its current month is not valid,
   its weight is 0. The other markets keep their one-sixth share and nothing is
   redistributed.
7. Weights are notional exposure as a fraction of NAV. The multiplier cap keeps
   gross exposure at or below 2, so no further scaling is applied. Positions are
   held until the next month-end.

Implementation notes
* Returns are computed per market on its own non-missing closes. The first return
  in the window has no prior close and is dropped.
* A month whose realised variance is not finite is treated as not valid.
* The engine's forced initial decision may not be a month-end. The month to date
  then stands in for the current month, subject to the same 15-return minimum.
* lookback = 600 sessions (more than 28 months) leaves room for 24 valid months.
* All six weights are returned at every decision, including zeros.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_RETURNS_PER_MONTH = 15
MAX_MONTHS = 24
MIN_MONTHS = 12
MAX_MULTIPLIER = 3.0
SHARE = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F", "6E=F", "ZC=F", "HG=F"]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        current_month = ctx.date.to_period("M")
        return {t: self._market_weight(prices[t], current_month) for t in self.universe}

    def _market_weight(self, closes: pd.Series, current_month: pd.Period) -> float:
        returns = closes.dropna().pct_change().dropna()
        squared = returns ** 2
        by_month = squared.groupby(squared.index.to_period("M"))
        variance = by_month.mean()
        count = by_month.count()
        valid = variance[
            (count >= MIN_RETURNS_PER_MONTH) & (variance > 0.0) & np.isfinite(variance)
        ]
        if current_month not in valid.index:
            return 0.0

        recent = valid.iloc[-MAX_MONTHS:]
        if len(recent) < MIN_MONTHS:
            return 0.0

        inverse = 1.0 / recent
        multiplier = min(float(inverse.loc[current_month] / inverse.mean()), MAX_MULTIPLIER)
        return (multiplier - 1.0) * SHARE
