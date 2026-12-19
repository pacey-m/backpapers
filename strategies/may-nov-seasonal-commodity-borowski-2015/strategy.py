"""May-long / November-short seasonal on industrial commodity futures.

Paper: Borowski, K. (2015), "Analysis of Selected Seasonality Effects in Market
of Rubber Future Contracts Quoted on Tokyo Commodity Exchange", International
Journal of Economics and Finance 7(9), 15-30. doi:10.5539/ijef.v7n9p15

Rules (meta.json "rules"):
1. Universe: CL=F and HG=F (front-month futures), each with a fixed 50%
   notional slice.
2. Decision at the last session of each month (monthly rebalance); the fill is
   at the next session's close, per the engine.
3. If the month that is about to start is May (decision made at the end of
   April): target weight +0.5 in each future.
4. If the month that is about to start is November (decision made at the end
   of October): target weight -0.5 in each future.
5. In all other months the target weights are 0 (flat), so a position opened
   for May or November is closed at the end of that month.
6. Gross exposure is therefore 1.0 in May and November and 0 otherwise. The
   strategy is in the market about 2 months of 12 and flat about 10 months
   of 12.

Implementation notes
* Pure calendar rule: prices are not used for the signal.
* "The month about to start" is the calendar month of the next session. On a
  month-end decision that is the month after ctx.date's month. The engine's one
  forced initial decision (late December 2017) is not a month-end; there the next
  session falls in the same month, so the current month is used (December: flat).
* lookback is kept small because no price history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.5
LONG_MONTH = 5    # May
SHORT_MONTH = 11  # November


class Strategy(BaseStrategy):
    universe = ["CL=F", "HG=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        upcoming = (month % 12) + 1 if ctx.is_month_end else month
        if upcoming == LONG_MONTH:
            w = SLICE
        elif upcoming == SHORT_MONTH:
            w = -SLICE
        else:
            w = 0.0
        return {t: float(w) for t in self.universe}
