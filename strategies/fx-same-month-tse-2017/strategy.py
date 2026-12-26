"""Same-calendar-month seasonality in currency futures.

Paper: Tse, Y. (2017), "Return seasonality in the foreign exchange market",
Applied Economics Letters. doi:10.1080/13504851.2017.1290766

Rules (meta.json "rules"):
1. The universe is the seven currency futures 6E=F, 6J=F, 6B=F, 6A=F, 6C=F,
   6S=F and 6N=F. The strategy decides on the last session of each month.
2. For each future, take the last available back-adjusted close of each calendar
   month. A month's return is that month-end close divided by the previous
   month-end close, minus 1.
3. Let m be the calendar month that follows the decision month (after a December
   decision, m is January).
4. A future's score is the simple average of its returns in calendar month m in
   the two previous occurrences of that month, i.e. about one and two years
   before the month about to be held.
5. A future is eligible only if both of these monthly returns can be computed
   from the available history. If fewer than four futures are eligible, hold no
   positions.
6. Rank the eligible futures by score, highest first. Break ties by ticker in
   alphabetical order.
7. Go long the two highest-ranked futures at +50% of NAV notional each, and
   short the two lowest-ranked at -50% of NAV each. All other futures have zero
   weight. Gross exposure is 200% and net exposure is zero.
8. Hold until the next month-end decision, when all weights are reset to the new
   targets.

Implementation notes
* With holding month H (the month after the decision month), the two returns are
  those of months H-12 and H-24, each measured from the preceding month-end
  close. No other month is substituted if one is missing.
* The oldest close needed is the month-end 24 months before the decision (about
  505 sessions back), so lookback = 540 sessions covers it.
* The engine's one forced initial decision, shortly before OOS_START, need not be
  a month-end. It is treated like any other: the holding month is the calendar
  month after the decision date's month.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

YEARS_BACK = (1, 2)
LEGS = 2
MIN_ELIGIBLE = 4
LEG_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = ["6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6N=F"]
    rebalance = "M"
    lookback = 540

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        holding_month = ctx.date.to_period("M") + 1

        total = pd.Series(0.0, index=prices.columns)
        for years in YEARS_BACK:
            target = holding_month - 12 * years
            closes = month_end.reindex([target - 1, target])
            total = total + (closes.iloc[1] / closes.iloc[0] - 1.0)
        score = total / len(YEARS_BACK)

        eligible = [t for t in self.universe if np.isfinite(score[t])]
        if len(eligible) < MIN_ELIGIBLE:
            return {}

        ranked = sorted(eligible, key=lambda t: (-score[t], t))
        target_weights = {t: 0.0 for t in self.universe}
        for ticker in ranked[:LEGS]:
            target_weights[ticker] = LEG_WEIGHT
        for ticker in ranked[-LEGS:]:
            target_weights[ticker] = -LEG_WEIGHT
        return target_weights
