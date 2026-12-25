"""Macromomentum: country equity index momentum.

Paper: Bhojraj, S. and Swaminathan, B. (2006), "Macromomentum: Returns
Predictability in International Equity Indices", The Journal of Business.
doi:10.1086/497416

Rules (meta.json "rules"):
1. Universe: the 36 country equity ETFs listed in instruments. All are both
   rankable and tradable.
2. Month-end prices are the adjusted close on the last NYSE session of each
   month.
3. At each month-end, form a new cohort: for every ETF compute the formation
   return as the month-end close divided by the month-end close six months
   earlier, minus 1 (no skipped month). Only ETFs with both prices are eligible.
4. Rank the eligible ETFs by formation return. Let n be the number of eligible
   ETFs divided by 4, rounded down. The n highest are winners and the n lowest
   are losers. If n is less than 1, the cohort is empty.
5. Within a cohort, each winner gets a weight of +1/n and each loser -1/n, so
   the cohort is 100% long and 100% short.
6. The portfolio held after a month-end is the equal-weighted average (one sixth
   each) of the cohorts formed at the current month-end and the five previous
   month-ends. Recompute all six cohorts from the price history on each
   rebalance date. Weights of the same ETF are summed, so long and short
   positions net out.
7. If fewer than six cohorts can be computed, average the cohorts that are
   available.
8. Gross exposure is therefore at most 200% of NAV. The strategy is long-short
   and roughly market neutral. Uninvested capital stays in cash.

Implementation notes
* A month-end row is the last row of each calendar month in the window. The
  decision date is the latest one. (The engine's one forced initial decision is
  not a month-end; there the latest close stands in for it.)
* Cohort k (k = 0..5) uses month-ends t-k and t-k-6, so 12 month-ends are needed
  for all six. lookback = 260 sessions always contains them.
* A cohort "can be computed" when the window reaches back to its starting
  month-end. A computable cohort with n < 1 is empty but still counts in the
  average.
* Ties in formation return are broken by ticker name (stable sort).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 6
HOLDING_MONTHS = 6
QUANTILES = 4


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWA", "EWO", "EWK", "EWZ", "EWC", "ECH", "MCHI", "EDEN",
        "EFNL", "EWQ", "EWG", "EWH", "INDA", "EIDO", "EIS", "EWI", "EWJ",
        "EWM", "EWW", "EWN", "ENZL", "NORW", "EPU", "EPHE", "EPOL", "EWS",
        "EZA", "EWY", "EWP", "EWD", "EWL", "EWT", "THD", "TUR", "EWU",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_end = prices.loc[~months.duplicated(keep="last")]

        total = pd.Series(0.0, index=self.universe)
        cohorts = 0
        for k in range(HOLDING_MONTHS):
            if len(month_end) < k + FORMATION_MONTHS + 1:
                break
            end = month_end.iloc[-1 - k]
            start = month_end.iloc[-1 - k - FORMATION_MONTHS]
            cohorts += 1

            returns = end / start - 1.0
            returns = returns[np.isfinite(returns)]
            n = len(returns) // QUANTILES
            if n < 1:
                continue

            ranked = returns.sort_index().sort_values(ascending=False, kind="stable")
            total.loc[ranked.index[:n]] += 1.0 / n
            total.loc[ranked.index[-n:]] -= 1.0 / n

        if cohorts > 0:
            total = total / cohorts
        return {t: float(total[t]) for t in self.universe}
