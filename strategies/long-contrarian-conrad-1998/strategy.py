"""18-month cross-sectional contrarian in S&P 500 stocks.

Paper: Conrad, J. S. and Kaul, G. (1998), "An Anatomy of Trading Strategies",
Review of Financial Studies 11(3), 489-519. doi:10.1093/rfs/11.3.489

Rules (meta.json "rules"):
1. Decide on the last session of each month. A month-end price is a stock's
   adjusted close on the last session of a calendar month in the price window.
   Let m be the current month-end.
2. Build up to 18 cohorts, one for each k = 0, 1, ..., 17. Cohort k has a
   formation window that ends at month-end m-k and starts at month-end m-k-18
   (18 months earlier). No month is skipped between formation and holding.
3. Use cohort k only if the price window contains month-end m-k-18. Early in the
   backtest, and because the window is limited to about 700 sessions, fewer than
   18 cohorts are available (expected roughly 6 to 16).
4. For each available cohort, the eligible stocks are current S&P 500 members
   that have a close on the decision date and at both the start and end
   month-ends of that cohort. Skip a cohort with fewer than 100 eligible stocks.
5. For each eligible stock compute its 18-month return
   r_i = P(m-k) / P(m-k-18) - 1. Let rbar be the equal-weighted mean of r_i over
   the cohort's eligible stocks.
6. Set the raw cohort weight of each stock to -(r_i - rbar), so stocks below the
   average are bought and stocks above it are shorted, in proportion to the
   distance from the average.
7. Scale each cohort so that its positive weights sum to +1.0 and its negative
   weights sum to -1.0. Stocks not eligible in a cohort have weight 0 in that
   cohort.
8. The target weight of each stock is the simple average of its weights across
   all available cohorts. Do not rescale after averaging, so gross exposure is at
   most 2.0 and net exposure is zero.
9. If no cohort is available, hold no positions. Rebalance to the target weights
   every month; uninvested capital stays in cash.

Implementation notes
* Window length: the engine's index-universe prices start in 2016, which limits
  lookback to about 500 sessions, not the roughly 700 mentioned in rule 3. We
  use 500, so only about 6 or 7 cohorts are available at each decision, the low
  end of the expected range.
* Month-end prices are the rows for the last session of each calendar month.
  Missing prices are not forward-filled.
* The decision date's close is the current month-end m. (The engine's forced
  initial decision is not a month-end; there the latest close stands in for it.)
* The average in rule 8 is over the cohorts actually used (skipped ones do not
  count).
* Raw weights sum to zero, so dividing by half the sum of their absolute values
  gives +1 long and -1 short. A cohort where that sum is zero is skipped.
* Final weights are multiplied by 0.99999 only to keep floating-point error from
  pushing gross exposure above 2.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 18
MAX_COHORTS = 18
MIN_STOCKS = 100
FLOAT_GUARD = 0.99999


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        is_month_end = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = prices.loc[is_month_end]
        current = prices.iloc[-1]

        total = pd.Series(0.0, index=prices.columns)
        cohorts = 0
        for k in range(MAX_COHORTS):
            end = len(month_end) - 1 - k
            start = end - FORMATION_MONTHS
            if start < 0:
                break
            p_end = month_end.iloc[end]
            p_start = month_end.iloc[start]
            eligible = current.notna() & p_end.notna() & p_start.notna()
            if int(eligible.sum()) < MIN_STOCKS:
                continue

            returns = p_end[eligible] / p_start[eligible] - 1.0
            raw = -(returns - returns.mean())
            side = float(raw.abs().sum()) / 2.0
            if side <= 0.0:
                continue

            total = total + (raw / side).reindex(prices.columns, fill_value=0.0)
            cohorts += 1

        if cohorts == 0:
            return {}

        target = total / cohorts * FLOAT_GUARD
        return {ticker: float(weight) for ticker, weight in target.items()}
