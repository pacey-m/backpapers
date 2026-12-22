"""Size effect in non-January months (IWM minus SPY).

Paper: Hendrawaty, E. and Huzaimah, R.A.F. (2019), "Testing of January Effect,
the Day of the Week Effect, and Size Effect: a Study of LQ45 Stocks in
Indonesia Stock Exchange", Jurnal Dinamika Manajemen 10(2).
doi:10.15294/jdm.v10i2.20620

Rules (meta.json "rules"):
1. Decide at each month-end session (monthly rebalance).
2. If the coming calendar month is January (the decision is on the last session
   of December), set all weights to 0.
3. Otherwise set IWM weight +0.5 and SPY weight -0.5 (gross exposure 1.0,
   dollar-neutral).
4. Hold the weights unchanged until the next month-end decision.
5. The strategy is flat about 1/12 of the time and otherwise long-short.

Implementation notes
* "The coming month is January" is read as "the decision date is in December",
  as the extraction notes say. This also covers the engine's one forced first
  decision two sessions before 2018-01-01. That decision is in late December
  but is not a month-end, and the position it sets is held through January, so
  it is flat.
* The signal uses only the calendar, not prices. lookback is kept small.
* Rule 4 needs no code: the engine lets holdings drift between monthly
  decisions. At each month-end the weights are reset to +0.5 / -0.5.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "IWM"
SHORT_TICKER = "SPY"
LEG_WEIGHT = 0.5
FLAT_DECISION_MONTH = 12  # decisions in December cover January -> flat


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month == FLAT_DECISION_MONTH:
            return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
        return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
