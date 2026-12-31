"""One-month cross-sectional reversal in futures.

Paper: Li, B., Qiu, J. and Wu, Y. (2010), "Momentum and seasonality in Chinese
stock markets", Journal of Money, Investment and Banking 17, 24-36.

Rules (meta.json "rules"):
1. Universe: the 17 futures listed in instruments, each using its back-adjusted
   front-contract daily series (our choice of market; the paper uses Chinese
   A-shares).
2. On the last session of each month, compute each future's return over that
   month: this month-end close divided by the previous month-end close, minus 1.
   No month or day is skipped, and there is no risk adjustment.
3. Rank the futures with a valid return in ascending order. Each extreme group
   holds 10% of them (one decile), rounded to the nearest whole number with at
   least one (our choice of rounding): 2 futures per side when all 17 are
   available.
4. Buy the lowest-return group (past losers) and short the highest-return group
   (past winners), equal-weighted within each side. The long side totals +100%
   of NAV and the short side -100% (our choice of scale), so with 2 per side
   each long is +50% and each short -50%. All other futures have zero weight.
5. Hold for one month, then re-rank and rebalance to the new target weights at
   each month-end. Portfolios from different months do not overlap, and there
   are no stops, filters or volatility scaling.

Implementation notes
* A month-end close is the close on the last row of each calendar month in the
  window, after forward-filling isolated gaps by at most MAX_FILL sessions. The
  decision date is the last row, so it is the current month-end. (The engine's
  forced initial decision is not a month-end; there the latest close stands in
  for it.)
* A future is eligible only if its return is finite, which needs a close at both
  month-ends.
* Group size k = max(1, floor(0.1 * n + 0.5)) for n eligible futures. With fewer
  than two eligible futures nothing is held.
* Ties are broken by the order of the instruments list (stable sort).
* lookback = 50 sessions always reaches back to the previous month-end.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

GROUP_FRACTION = 0.10
SIDE_EXPOSURE = 1.0
MAX_FILL = 5


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F", "ZC=F",
        "ZS=F", "ZW=F", "LE=F", "HE=F", "6E=F", "6J=F", "6B=F", "6A=F",
    ]
    rebalance = "M"
    lookback = 50

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        closes = prices.reindex(columns=self.universe).ffill(limit=MAX_FILL)
        month_end = closes.groupby(closes.index.to_period("M")).tail(1)
        if len(month_end) < 2:
            return target

        returns = month_end.iloc[-1] / month_end.iloc[-2] - 1.0
        returns = returns[np.isfinite(returns)]
        count = len(returns)
        if count < 2:
            return target

        size = max(1, math.floor(GROUP_FRACTION * count + 0.5))
        ranked = returns.sort_values(kind="stable")

        for ticker in ranked.index[:size]:
            target[ticker] = SIDE_EXPOSURE / size
        for ticker in ranked.index[-size:]:
            target[ticker] = -SIDE_EXPOSURE / size
        return target
