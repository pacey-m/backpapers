"""Yield-curve slope timing of intermediate Treasuries.

Paper: Wei, M. and Wright, J. H. (2013), "Reverse Regressions and Long-Horizon
Forecasting", Journal of Applied Econometrics 28(3), 353-371.
doi:10.1002/jae.1274

The paper reports a predictive regression and tests no trade: the trading rule
below is ours.

Rules (meta.json "rules"):
1. At the last session of each month, compute the yield-curve slope as the close
   of the 10-year Treasury yield (^TNX) minus the close of the 13-week Treasury
   bill rate (^IRX), both in percent.
2. Give that month-end a call of +1 if the slope is above zero, -1 if it is below
   zero and 0 if it is exactly zero. The positive direction is the paper's
   finding; using only the sign, with the cut at zero, is our choice.
3. Each call is held for twelve months, the horizon of the paper's finding. The
   position p is the simple average of the calls of the latest twelve month-ends,
   including the current one, which is equivalent to twelve overlapping holdings
   of 1/12 each (our choice of implementation). Hold nothing until twelve
   month-end calls exist.
4. Set the weight of IEI to 0.5 x p and the weight of IEF to 0.5 x p (equal split
   is our choice), so gross exposure is at most 100% of NAV; negative values are
   short positions. The rest stays in cash. Weights are reset at every month-end
   and trade at the next close.

Implementation notes
* ^TNX and ^IRX are signals only and always have weight 0 (they are left out of
  the returned weights).
* A month-end value is the last available close of each series on or before that
  month's last session (gaps are forward-filled).
* The calls are rebuilt from prices at every decision. Only the latest twelve
  month-ends matter, so lookback = 300 sessions (about 14 months) is enough.
* Only completed months get a call. The engine's one forced initial decision is
  not a month-end, so there the unfinished month is dropped and the twelve calls
  end at the previous month-end.
* If any of the twelve slopes is unknown, nothing is held.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_YIELD = "^TNX"
SHORT_RATE = "^IRX"
BONDS = ("IEI", "IEF")
HOLD_MONTHS = 12
BOND_SHARE = 0.5


class Strategy(BaseStrategy):
    universe = ["IEI", "IEF", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        yields = prices[[LONG_YIELD, SHORT_RATE]].ffill()
        month_end = yields.groupby(yields.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]

        slope = (month_end[LONG_YIELD] - month_end[SHORT_RATE]).iloc[-HOLD_MONTHS:]
        if len(slope) < HOLD_MONTHS or slope.isna().any():
            return {t: 0.0 for t in BONDS}

        position = float(np.sign(slope.to_numpy()).mean())
        return {t: BOND_SHARE * position for t in BONDS}
