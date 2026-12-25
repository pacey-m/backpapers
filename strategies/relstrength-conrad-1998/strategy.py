"""Return-weighted relative strength (6-month momentum) in S&P 500 stocks.

Paper: Conrad, J. S. and Kaul, G. (1998), "An Anatomy of Trading Strategies",
Review of Financial Studies 11(3), 489-519. doi:10.1093/rfs/11.3.489

Rules (meta.json "rules"):
1. Universe on each decision date: the S&P 500 members on that date. Decide on
   the last session of each month.
2. Month-end prices are the adjusted close on the last session of each calendar
   month in the price window; the decision date is month-end 0 and month-end k is
   k months earlier.
3. Build six cohorts, k = 0, 1, ..., 5. For cohort k, each current member with a
   valid close at both month-end k and month-end k+6 has formation return
   R = close(month-end k) / close(month-end k+6) - 1. No month is skipped.
4. Within cohort k, let Rbar be the equal-weighted average of R over the eligible
   stocks. Each stock's raw weight is R - Rbar: positive (long) for stocks above
   average, negative (short) for stocks below average.
5. Scale each cohort so that its positive weights sum to +1.0 and its negative
   weights sum to -1.0 (100% of NAV long, 100% short).
6. The target weight of each stock is the average of its weights across the six
   cohorts, counting zero for a cohort in which it is not eligible. This is the
   same as holding each monthly cohort for six months with one sixth of the
   capital.
7. Do not rescale after averaging: offsetting positions between cohorts may leave
   gross exposure below 2. Stocks that are no longer members get zero weight.
   Trade to the target weights every month.

Implementation notes
* Month-end closes are taken from the last row of each calendar month, so a
  missing month-end price stays missing (nothing is forward-filled).
* On the engine's forced initial decision, which is not a month-end, the
  decision date's close stands in as month-end 0.
* From the extraction notes: a cohort whose earlier month-end is not in the
  window, or with fewer than 100 eligible stocks, is left out, and the average
  is over the remaining cohorts. With no valid cohort, nothing is held.
* A cohort with no dispersion in returns cannot be scaled and is also left out.
* lookback = 260 sessions covers the 12 month-ends (0 to 11) needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

N_COHORTS = 6
FORMATION_MONTHS = 6
MIN_STOCKS = 100


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_ends = prices.loc[~months.duplicated(keep="last")]

        total = pd.Series(0.0, index=prices.columns)
        n_cohorts = 0
        for k in range(N_COHORTS):
            if len(month_ends) < k + FORMATION_MONTHS + 1:
                break
            end = month_ends.iloc[-1 - k]
            start = month_ends.iloc[-1 - k - FORMATION_MONTHS]
            eligible = (end > 0.0) & (start > 0.0)
            if int(eligible.sum()) < MIN_STOCKS:
                continue

            formation = end[eligible] / start[eligible] - 1.0
            excess = formation - formation.mean()
            longs = excess.clip(lower=0.0)
            shorts = excess.clip(upper=0.0)
            long_sum = float(longs.sum())
            short_sum = float(-shorts.sum())
            if long_sum <= 0.0 or short_sum <= 0.0:
                continue

            cohort = longs / long_sum + shorts / short_sum
            total = total.add(cohort.reindex(total.index, fill_value=0.0))
            n_cohorts += 1

        if n_cohorts == 0:
            return {}
        target = total / n_cohorts
        return {ticker: float(w) for ticker, w in target.items() if w != 0.0}
