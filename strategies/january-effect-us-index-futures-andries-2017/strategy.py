"""January effect on US equity index futures.

Paper: Andries, A. M., Ihnatov, I. and Sprincean, N. (2017), "Do Seasonal
Anomalies Still Exist in Central and Eastern European Countries? A Conditional
Variance Approach", Romanian Journal of Economic Forecasting 20(4), 60-83.

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, RTY=F, each with a target weight of one third (about
   +0.333) of NAV when invested.
2. Decisions are taken on the last NYSE session of each month (monthly
   rebalance), and trades fill at the next session's close under the engine's
   rule.
3. At the last session of December, set the weights of the three futures to
   +1/3 each (total gross exposure 1.0).
4. At the last session of January, set all weights to 0.
5. At the last session of every other month, keep all weights at 0, so the
   portfolio is flat from February to December.
6. No shorts, no leverage, no signal filters; the strategy is invested about
   one month a year (roughly 8% of the time).

Implementation notes
* The decision is made from the calendar month of the decision date alone:
  a decision dated in December sets +1/3 on each future; a decision in any
  other month sets all weights to 0. No price data is used.
* The engine's one forced initial decision falls two sessions before
  2018-01-01, so it is dated in December 2017 and is not that month's last
  session. Because it is dated in December, it opens the January position a
  few sessions early, which is a small deviation from rule 3.
* On the month-ends from February to November the target is already 0, so
  returning zeros trades nothing.
* Weights are notional futures exposure, so the gross exposure is 1.0 and no
  cash is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_MONTH = 12  # hold from the last session of December to the last of January
WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        w = WEIGHT if ctx.date.month == ENTRY_MONTH else 0.0
        return {t: float(w) for t in self.universe}
