"""Six-month price momentum, winners minus losers, overlapping cohorts.

Paper: Chan, L. K. C., Jegadeesh, N. and Lakonishok, J. (1996), "Momentum
Strategies", The Journal of Finance 51(5), 1681-1713.
doi:10.1111/j.1540-6261.1996.tb05222.x

Rules (meta.json "rules"):
1. Decide on the last session of each month t, using only the stocks that are
   S&P 500 members on that date. A month-end price is the adjusted close on the
   last session of a calendar month.
2. Build six cohorts, one for each formation month-end m = t, t-1, t-2, t-3,
   t-4 and t-5.
3. For cohort m, each stock's formation return is its month-end price at m
   divided by its month-end price at m-6, minus 1. No month or week is skipped
   between formation and holding.
4. A stock is eligible for cohort m if it is a member on date t and has valid
   prices at month-ends m-6 and m, and on date t.
5. Rank the eligible stocks of cohort m by formation return. Let n be the number
   of eligible stocks divided by 10, rounded down. The n highest are the winners
   and the n lowest are the losers.
6. Within cohort m, give each winner a weight of +1/n and each loser a weight of
   -1/n.
7. A stock's target weight is the sum of its weights across the six cohorts
   divided by 6. Long and short positions in the same stock net against each
   other.
8. The portfolio is therefore at most 100% long and 100% short (gross exposure
   at most 2). Stocks in no cohort, or no longer in the index, get zero weight.
9. If fewer than six cohorts can be formed, average the cohorts that are
   available; a cohort needs at least 20 eligible stocks.

Implementation notes
* The columns of ``prices`` are the index members on the decision date.
* A month-end price is the close on the last session of the month in the window.
  If a stock has no price on that session it is missing for that month-end; no
  earlier close is substituted and nothing is forward-filled.
* The decision date's row stands for month-end t. (The engine's one forced
  initial decision is not a month-end; there the latest close is used.)
* Ties in formation return are ranked by ticker name (alphabetically first ranks
  higher).
* With fewer than six valid cohorts the sum is divided by the number of valid
  cohorts; with none, nothing is held.
* Gross exposure is trimmed only to remove floating-point excess over 2.
* lookback = 260 sessions covers the 12 month-ends (t-11 to t) that are needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 6
COHORTS = 6
FRACTION_DIVISOR = 10
MIN_ELIGIBLE = 20
MAX_GROSS = 2.0 - 1e-9
ZERO_TOL = 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).tail(1)
        current = prices.iloc[-1]
        total = pd.Series(0.0, index=prices.columns)
        cohorts = 0

        for age in range(COHORTS):
            end_row = len(month_end) - 1 - age
            start_row = end_row - FORMATION_MONTHS
            if start_row < 0:
                break
            start = month_end.iloc[start_row]
            end = month_end.iloc[end_row]
            eligible = (start > 0) & (end > 0) & current.notna()
            returns = end[eligible] / start[eligible] - 1.0
            if len(returns) < MIN_ELIGIBLE:
                continue

            ranked = returns.sort_index().sort_values(ascending=False, kind="stable")
            n = len(ranked) // FRACTION_DIVISOR
            total.loc[ranked.index[:n]] += 1.0 / n
            total.loc[ranked.index[-n:]] -= 1.0 / n
            cohorts += 1

        if cohorts == 0:
            return {}

        target = total / cohorts
        target = target[target.abs() > ZERO_TOL]
        gross = float(target.abs().sum())
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross)
        return {ticker: float(weight) for ticker, weight in target.items()}
