"""January effect in international country ETFs.

Paper: Patel, J. B. (2016), "The January Effect Anomaly Reexamined In Stock
Returns", Journal of Applied Business Research 32(1).
doi:10.19030/jabr.v32i1.9540

Rules (meta.json "rules"):
1. Universe: the 16 country ETFs listed in instruments, equal weight (1/16 each
   when invested).
2. Decisions are made at each month-end (last NYSE session of the month).
3. At the last session of December, set each ETF's target weight to 1/16 (total
   100% long). The trade executes at the next session's close, which is the
   first January session.
4. At the last session of January, set all weights to 0 (cash). Hold cash
   through the remaining months.
5. At every other month-end, return no change from the current position (0 in
   non-January months, held 1/16 each during January).
6. No shorting, no leverage, no signal other than the calendar month. Cash
   earns nothing.

Implementation notes
* The only input is the decision date's calendar month (ctx.date); prices are
  not used.
* The engine's one forced initial decision (two sessions before OOS_START, in
  late December) is not a month-end. Because rule 2 allows decisions only at
  month-ends, that call returns None (no change, so the portfolio stays in
  cash). The December month-end decision a few sessions later then invests as
  rule 3 says.
* The extraction notes suggest dropping ETFs with missing prices and
  re-weighting the rest. The rules do not include this step, and the engine
  never passes missing prices: an ETF that started late delays the backtest
  start instead. The weight is therefore always a fixed 1/16 per ETF.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = [
    "EWJ", "EWG", "EWU", "EWQ", "EWC", "EWA", "EWH", "EWS",
    "EWY", "EWT", "EWZ", "EWW", "INDA", "EZA", "EWI", "EWP",
]
WEIGHT = 1.0 / 16.0
ENTRY_MONTH = 12  # decide at December's last session -> hold through January
EXIT_MONTH = 1    # decide at January's last session -> back to cash


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not ctx.is_month_end:
            return None
        month = ctx.date.month
        if month == ENTRY_MONTH:
            return {t: WEIGHT for t in self.universe}
        if month == EXIT_MONTH:
            return {t: 0.0 for t in self.universe}
        return None
