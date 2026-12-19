"""January effect in Euro country ETFs (France, Germany, Italy, Spain).

Paper: Rossi, M. and Gunardi, A. (2018), "Efficient Market Hypothesis And Stock
Market Anomalies: Empirical Evidence In Four European Countries", Journal of
Applied Business Research 34(1). doi:10.19030/jabr.v34i1.10111

Rules (meta.json "rules"):
1. Universe: EWQ, EWG, EWI, EWP, each with a 25% weight when invested.
2. Decide at each month-end session (monthly rebalance).
3. If the decision date is the last session of December, set 25% in each of
   the four ETFs. The trade fills at the next session's close, which is the
   first session of January.
4. If the decision date is the last session of January, move all weights to 0
   (cash). Cash earns nothing.
5. On every other month-end, hold weights at 0, or at 25% each if the position
   is still in the January holding period.
6. Expected time in the market is about 1/12 of the year, with no shorting and
   no leverage.

Implementation notes
* The January holding period runs from the last December decision to the last
  January decision, so no other month-end decision falls inside it: rule 5
  reduces to "hold 0" at every month-end except December's.
* The rule is a pure function of the calendar: invested (25% each) only when
  the decision date is the last session of December (``ctx.is_month_end`` and
  month 12); otherwise all weights are 0.
* The engine's one forced initial decision (two sessions before 2018-01-01) is
  not a month-end, so it returns zeros; the regular decision on the last
  session of December 2017 then enters for January 2018.
* Prices are not used; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.25
ENTRY_MONTH = 12


class Strategy(BaseStrategy):
    universe = ["EWQ", "EWG", "EWI", "EWP"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        invested = bool(ctx.is_month_end) and ctx.date.month == ENTRY_MONTH
        w = WEIGHT if invested else 0.0
        return {t: float(w) for t in self.universe}
