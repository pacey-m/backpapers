"""Momentum in low-credit-quality stocks (volatility proxy).

Paper: Avramov, D., Chordia, T., Jostova, G. and Philipov, A. (2007),
"Momentum and Credit Rating", The Journal of Finance 62(5), 2503-2520.
doi:10.2139/ssrn.739324

Rules (meta.json "rules"):
1. Rebalance on the last session of each month. The universe is the S&P 500
   members on the decision date.
2. Build six cohorts, one for each formation month-end f: the decision date and
   each of the five month-ends before it. All cohorts are recomputed from price
   history on every decision date, using only the decision date's members.
3. For a cohort formed at month-end f, a stock is eligible if it has a month-end
   close both 7 months and 1 month before f, and at least 200 daily returns
   among the 252 sessions ending at f.
4. Credit-quality proxy: for each eligible stock, compute the standard deviation
   of its daily returns over the 252 sessions ending at f. Keep the third of
   eligible stocks with the highest volatility (the "junk" group).
5. Momentum signal: the close at the month-end 1 month before f divided by the
   close at the month-end 7 months before f, minus 1.
6. Within the junk group, rank by the momentum signal. The top fifth are winners
   and the bottom fifth are losers, each fifth being the number of stocks in the
   group divided by 5, rounded down.
7. In each cohort, winners are equal-weighted on the long side with a total of
   +50%/6 of NAV, and losers are equal-weighted on the short side with a total
   of -50%/6 of NAV.
8. The target weight of a stock is the sum of its weights across the six
   cohorts, so opposite positions net out.
9. Stocks not selected get weight 0. Uninvested capital stays in cash.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window. The decision date is the current month-end. (On the engine's one forced
  initial decision, which is not a month-end, the latest close stands in for it.)
* Daily returns are not forward-filled, so a missing price gives a missing return.
* The junk group size is floor(eligible / 3) and each leg is floor(group / 5).
* A cohort is skipped, leaving its 1/6 share uninvested, if the window is too
  short for it or its junk group has fewer than 5 stocks.
* Ties in volatility or momentum are broken by ticker.
* lookback = 400 sessions covers the 252 returns ending five month-ends back.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_COHORTS = 6
FORMATION_START = 7  # months before f
SKIP = 1             # months before f
VOL_WINDOW = 252
MIN_RETURNS = 200
JUNK_DIVISOR = 3
LEG_DIVISOR = 5
SIDE = 0.50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        stocks = prices.sort_index(axis=1)
        months = stocks.index.to_period("M")
        month_end = stocks.groupby(months).last()
        # Row position of each month's last session, in the order of month_end.
        end_rows = np.flatnonzero(~months.duplicated(keep="last"))
        returns = stocks / stocks.shift(1) - 1.0

        total = pd.Series(0.0, index=stocks.columns)
        for k in range(N_COHORTS):
            f = len(month_end) - 1 - k
            if f < FORMATION_START:
                continue
            end = int(end_rows[f])
            if end < VOL_WINDOW:  # the first row of the window has no return
                continue

            window = returns.iloc[end - VOL_WINDOW + 1 : end + 1]
            past = month_end.iloc[f - FORMATION_START]
            recent = month_end.iloc[f - SKIP]
            eligible = past.notna() & recent.notna() & (window.count() >= MIN_RETURNS)
            names = stocks.columns[eligible.to_numpy()]

            n_junk = len(names) // JUNK_DIVISOR
            leg = n_junk // LEG_DIVISOR
            if leg == 0:
                continue

            volatility = window[names].std().sort_values(ascending=False, kind="stable")
            junk = volatility.index[:n_junk].sort_values()
            momentum = (recent[junk] / past[junk] - 1.0).sort_values(ascending=False, kind="stable")

            stock_weight = SIDE / N_COHORTS / leg
            total.loc[momentum.index[:leg]] += stock_weight
            total.loc[momentum.index[-leg:]] -= stock_weight

        return {ticker: float(w) for ticker, w in total.items() if abs(w) > 1e-12}
