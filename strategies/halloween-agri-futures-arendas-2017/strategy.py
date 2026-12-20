"""Halloween effect in agricultural futures (long winter, short summer).

Paper: Arendas, P. (2017), "The Halloween effect on the agricultural
commodities markets", Agricultural Economics (Zemedelska ekonomika) 63(10),
441-448. doi:10.17221/45/2016-agricecon

Rules (meta.json "rules"):
1. Universe: ZC=F, ZS=F, ZL=F, ZM=F, TT=F, KT=F, equal weight, each with
   absolute weight 1/6 (gross exposure 1.0).
2. Decision at the last NYSE session of each month (monthly rebalance); trades
   fill at the next session's close.
3. Winter regime: if the decision month is October, November, December,
   January, February or March, set every weight to +1/6 (long).
4. Summer regime: if the decision month is April, May, June, July, August or
   September, set every weight to -1/6 (short).
5. So the long position starts at the October month-end close and flips to
   short at the April month-end close, as in the paper's first alternative
   (last trading day of April to last trading day of October).
6. No leverage beyond gross 1.0. The strategy is always invested, long or short.

Implementation notes
* The regime depends only on the calendar month of the decision date
  (ctx.date.month); no price signal is used, so lookback is minimal.
* Every month-end returns the full equal weights, so drifted positions are
  reset to exactly +/-1/6 each month (the simplest reading of "set every
  weight").
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end; the same calendar-month rule applies there.
* Futures weights are notional exposure; positions need no cash.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 1.0 / 6.0
WINTER_MONTHS = {10, 11, 12, 1, 2, 3}


class Strategy(BaseStrategy):
    universe = ["ZC=F", "ZS=F", "ZL=F", "ZM=F", "TT=F", "KT=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        sign = 1.0 if ctx.date.month in WINTER_MONTHS else -1.0
        return {t: float(sign * WEIGHT) for t in self.universe}
