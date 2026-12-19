"""S&P 500 equal-weight rebalanced minus buy-and-hold spread.

Paper: Andreev, M. A. and Howden, J. (2026), "Non-Extractability of the
Rebalancing Premium", SSRN working paper. doi:10.2139/ssrn.7718659

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point-in-time).
   Decisions are made at the last session of each month.
2. Reset date: the most recent December month-end session within the available
   history. If the history contains no December month-end, use the first
   month-end available. The buy-and-hold basket starts at equal weights on the
   reset date.
3. Buy-and-hold basket: take the names that are current members on the decision
   date and also have a valid close on the reset date. Set the weight of each
   name to P_t/P_reset, divided by the sum of this ratio across those names.
   This is an equal-weight start that drifts with relative performance, so the
   weights sum to 1.
4. Rebalanced basket: equal weight 1/N across all current members that have a
   valid close on the decision date, so weights sum to 1.
5. Target weight of each stock = (+1/N from the rebalanced basket) minus
   (drifted buy-and-hold weight). Names that are in only one basket get only
   that leg. Gross exposure is at most about 2 and net exposure is about 0.
6. At each December month-end the buy-and-hold basket resets to equal weights,
   so the net weights are zero for names present in both baskets at that date,
   apart from membership changes. Positions are held until the next month-end
   rebalance.

Implementation notes
* Month-end sessions are the last row of each calendar month in the window.
  The current month counts as ended only when ctx.is_month_end is true, so the
  engine's forced first decision (late December 2017, not a month-end) uses
  the previous December month-end rather than itself. At a December month-end
  decision the reset date is the decision date itself, so the spread is ~0.
* lookback = 300 sessions (about 14 months) always contains the most recent
  December month-end, so the "first month-end" fallback is only a safeguard.
* A valid close is a finite, positive price. Members are the columns of
  ``prices`` on the decision date (the universe has no extra tickers).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RESET_MONTH = 12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # Month-end sessions in the window (last row of each calendar month).
        idx = pd.Series(prices.index, index=prices.index)
        month_ends = idx.groupby(prices.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_ends = month_ends.iloc[:-1]  # current month has not ended yet
        if len(month_ends) == 0:
            return {}
        decembers = month_ends[month_ends.dt.month == RESET_MONTH]
        reset_date = decembers.iloc[-1] if len(decembers) > 0 else month_ends.iloc[0]

        p_t = prices.iloc[-1]
        p_reset = prices.loc[reset_date]

        valid_t = np.isfinite(p_t) & (p_t > 0)
        n = int(valid_t.sum())
        if n == 0:
            return {}
        rebal = pd.Series(0.0, index=prices.columns)
        rebal[valid_t] = 1.0 / n

        valid_bh = valid_t & np.isfinite(p_reset) & (p_reset > 0)
        bh = pd.Series(0.0, index=prices.columns)
        if bool(valid_bh.any()):
            ratio = p_t[valid_bh] / p_reset[valid_bh]
            total = float(ratio.sum())
            if np.isfinite(total) and total > 0:
                bh[valid_bh] = ratio / total

        net = (rebal - bh).sort_index()
        return {
            str(t): float(w)
            for t, w in net.items()
            if np.isfinite(w) and w != 0.0
        }
