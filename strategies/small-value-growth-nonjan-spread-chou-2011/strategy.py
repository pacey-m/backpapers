"""Small-cap value minus growth spread, non-January months.

Paper: Chou, J., Das, P. and Rao, S. P. U. (2011), "The value premium and the
January effect", Managerial Finance. doi:10.1108/03074351111134727

Rules (meta.json "rules"):
1. Decide at each month-end (last NYSE session of the month). Trades fill at
   the next session's close, as the engine does.
2. If the month is January through November: target weights are +0.5 IJS and
   -0.5 IJT (gross exposure 1, dollar-neutral). This holds the spread during
   the following month, i.e. February through December.
3. If the month is December: target weights are 0 for both, so the portfolio
   is flat during January.
4. No other signal, leverage or stop. Cash earns nothing while flat. The
   strategy is expected to be flat about one month in twelve.

Implementation notes
* The month is the calendar month of the decision date ``ctx.date``.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end. It falls in late December, so the December rule applies
  there too and the portfolio starts flat. The first spread position is set at
  the January month-end.
* Prices are not used, so only a small lookback is requested.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG = "IJS"
SHORT = "IJT"
LEG_WEIGHT = 0.5
FLAT_MONTH = 12  # December decision -> flat during January


class Strategy(BaseStrategy):
    universe = ["IJS", "IJT"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month == FLAT_MONTH:
            return {LONG: 0.0, SHORT: 0.0}
        return {LONG: LEG_WEIGHT, SHORT: -LEG_WEIGHT}
