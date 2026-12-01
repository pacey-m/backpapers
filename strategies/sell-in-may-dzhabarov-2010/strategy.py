"""Sell in May and go away, in US small caps (Halloween indicator).

Paper: Dzhabarov, C. and Ziemba, W. T. (2010), "Do Seasonal Anomalies Still
Work?", The Journal of Portfolio Management 36(3). doi:10.3905/jpm.2010.36.3.093

Rules (meta.json "rules"):
1. The only traded instrument is IWM. Rebalance on the last NYSE session of
   each calendar month.
2. On a rebalance date whose calendar month is October, November, December,
   January, February or March, set IWM to 100% of NAV. This means the coming
   month is one of November to April.
3. On a rebalance date whose calendar month is April, May, June, July, August
   or September, set IWM to 0%. This means the coming month is one of May to
   October. The whole NAV then sits in cash earning the T-bill rate.
4. No other signal, filter, leverage or shorting is used. Weights are always
   either {IWM: 1.0} or {IWM: 0.0}.
5. Trades execute at the close of the session after the decision (the engine's
   standard execution), so each switch happens at the close of the first
   session of May or November.

Implementation notes
* The signal depends only on the calendar month of the decision date
  (ctx.date), never on prices or on how much history is passed in. A decision
  date that is not a month-end (such as the engine's forced first decision in
  late December 2017) is handled the same way: December means invested.
* An explicit IWM weight is always returned, including 0.0, so the engine
  moves fully to cash in the out-of-market half.
* lookback is minimal because no price history is used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

INVESTED_MONTHS = frozenset({10, 11, 12, 1, 2, 3})
IN_WEIGHT = 1.0
OUT_WEIGHT = 0.0


class Strategy(BaseStrategy):
    universe = ["IWM"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        invested = int(ctx.date.month) in INVESTED_MONTHS
        return {"IWM": IN_WEIGHT if invested else OUT_WEIGHT}
