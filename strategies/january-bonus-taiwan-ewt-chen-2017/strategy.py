"""Taiwan January bonus effect (EWT held in January).

Paper: Chen, C.-S., Cheng, J.-C., Lin, F.-C. and Peng, C.-W. (2017), "The role
of house money effect and availability heuristic in investor behavior",
Management Decision. doi:10.1108/md-10-2016-0725

Rules (meta.json "rules"):
1. Decisions are made at each month-end session.
2. At the last session of December, set the EWT target weight to 1.0 (long,
   unleveraged). Execution is at the next session's close, as the engine does.
3. At every other month-end, including the January month-end, set the target
   weight to 0 (cash). Cash earns nothing.
4. The strategy is therefore in the market only during January, about 1/12 of
   the time, and out roughly 11/12 of the time.
5. No shorting and no leverage.

Implementation notes
* The weight is 1.0 only when the decision date is a month-end session
  (ctx.is_month_end) in December; every other decision returns 0.
* The engine's one forced initial decision (two sessions before OOS_START, in
  late December but not the month-end session) is not "the last session of
  December", so it returns 0. The real December month-end decision follows a
  few sessions later and enters the position.
* With the engine's one-session execution lag, the position is bought at the
  close of the first January session and sold at the close of the first
  February session.
* The rule needs no price history; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWT"
ENTRY_MONTH = 12  # decide to go long at December's last session
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["EWT"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.is_month_end and ctx.date.month == ENTRY_MONTH:
            return {TICKER: LONG_WEIGHT}
        return {TICKER: 0.0}
