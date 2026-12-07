"""Concentrated long-only 12-1 momentum: top 6 S&P 500 winners.

Paper: Wang, J. (2026), "Risk-Adjusted Returns in S&P 500 with Long-Only
Cross-Sectional Momentum Strategy", Advances in Economics Management and
Political Sciences, 121-127. doi:10.54254/2754-1169/2026.38737

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on the decision date, as supplied by the
   engine's SP500 universe.
2. Rebalance on the last trading session of each month.
3. Form month-end prices from the daily adjusted closes by taking the last
   available close of each calendar month. The current decision date is
   month-end m0.
4. For each member, compute the momentum signal as P(m-1) / P(m-12) - 1, where
   P(m-k) is the month-end close k months before the decision month-end. This
   is the cumulative return over the 11 months ending one month before the
   decision date, skipping the most recent month (the 12-1 signal).
5. Exclude stocks that lack a valid price at either month-end P(m-1) or
   P(m-12), or whose price is missing or not positive on the decision date.
6. Rank the remaining stocks by the signal in descending order and select the
   top 6.
7. Set each selected stock's weight to 1/6 of NAV. All other stocks get weight
   0. The portfolio is fully invested and long-only, with no cash except when
   fewer than 6 stocks qualify; in that case each qualifying stock gets 1/6 and
   the rest stays in uninvested cash.
8. Hold the positions until the next month-end rebalance.

Implementation notes
* Month-end closes are the last non-NaN close of each calendar month in the
  window (groupby(...).last() skips NaN), i.e. the "last available close".
  The decision date's month is m0; P(m-1) and P(m-12) are the rows 1 and 12
  before it.
* A stock with a non-positive P(m-12) is excluded (signal undefined).
* If the window holds fewer than 13 month-end rows, no positions are held.
* Ties in the signal are broken by ticker (ascending), so results are
  deterministic.
* Weights are returned only for selected columns of ``prices``; every other
  stock (including held stocks no longer selected or no longer in the index)
  gets weight 0.
* The engine's forced first decision is not a month-end; there the decision
  date's partial month is treated as m0.
* lookback = 300 sessions always contains the month-ends m0 through m-12.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TOP_N = 6
SKIP_MONTHS = 1
FORMATION_MONTHS = 12
WEIGHT = 1.0 / TOP_N


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_MONTHS + 1:
            return {}

        p_recent = month_end.iloc[-1 - SKIP_MONTHS]
        p_start = month_end.iloc[-1 - FORMATION_MONTHS]
        current = prices.iloc[-1]

        valid = (
            p_recent.notna()
            & p_start.notna()
            & (p_start > 0)
            & current.notna()
            & (current > 0)
        )
        if not valid.any():
            return {}

        signal = (p_recent[valid] / p_start[valid] - 1.0).astype(float)
        signal = signal[signal.notna() & (signal.abs() != float("inf"))]
        if signal.empty:
            return {}

        ranked = pd.DataFrame({"sig": signal.to_numpy(), "tic": signal.index.astype(str)})
        ranked = ranked.sort_values(["sig", "tic"], ascending=[False, True])
        selected = ranked["tic"].iloc[:TOP_N].tolist()
        return {t: float(WEIGHT) for t in selected}
