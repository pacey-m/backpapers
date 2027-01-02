"""Stock-bond switching by one-month relative strength.

Paper: Hens, T., Schenk-Hoppé, K. R. and Woesthoff, M.-H. (2019), "Escaping the
Backtesting Illusion", The Journal of Portfolio Management.
doi:10.3905/jpm.2019.1.123

Rules (meta.json "rules"):
1. Decide once a month, on the last session of each month, and hold the resulting
   weights until the next monthly decision.
2. For each calendar month, take the index price level q as the average of all
   daily closes of ^GSPC in that month. Compute r = q(t) / q(t-1) - 1, where t is
   the month that ends on the decision date. Dividends are not part of r.
3. Take the 10-year yield of month t-1 as the average of the daily ^TNX closes in
   that month, and convert it to a monthly rate: i = yield / 100 / 12.
4. Compute s = r / (i + |r|), with i from month t-1. Set s = 0 if the
   denominator is zero.
5. Compute the stock share lambda = arctan(5 * s) / pi + 1/2.
6. Set the SPY weight to lambda and the IEF weight to 1 - lambda. ^GSPC and ^TNX
   always have weight 0.

Implementation notes
* Monthly averages use the daily closes up to and including the decision date,
  ignoring NaNs. At a month-end that is the whole of month t. At the engine's one
  forced initial decision, which is not a month-end, month t is averaged over the
  sessions seen so far.
* If ^GSPC for month t or t-1, or ^TNX for month t-1, is missing, no position is
  changed. A missing month is never forward-filled.
* ^TNX is quoted in percent. A monthly average above 20 is taken to be on the old
  times-ten scale and divided by 10. The monthly rate is floored at 0.
* lookback = 70 sessions always contains the whole of months t-1 and t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

AGGRESSIVENESS = 5.0
TIMES_TEN_THRESHOLD = 20.0
STOCK = "SPY"
BOND = "IEF"
INDEX = "^GSPC"
YIELD = "^TNX"


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "^GSPC", "^TNX"]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        monthly = prices[[INDEX, YIELD]].groupby(prices.index.to_period("M")).mean()
        current = ctx.date.to_period("M")
        previous = current - 1
        if current not in monthly.index or previous not in monthly.index:
            return None

        q_now = float(monthly.loc[current, INDEX])
        q_prev = float(monthly.loc[previous, INDEX])
        annual_yield = float(monthly.loc[previous, YIELD])
        if not (np.isfinite(q_now) and np.isfinite(q_prev) and np.isfinite(annual_yield)) or q_prev <= 0.0:
            return None

        if annual_yield > TIMES_TEN_THRESHOLD:
            annual_yield /= 10.0
        rate = max(annual_yield / 100.0 / 12.0, 0.0)

        change = q_now / q_prev - 1.0
        denominator = rate + abs(change)
        signal = change / denominator if denominator > 0.0 else 0.0
        share = float(np.arctan(AGGRESSIVENESS * signal) / np.pi + 0.5)

        return {STOCK: share, BOND: 1.0 - share, INDEX: 0.0, YIELD: 0.0}
