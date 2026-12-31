"""Buy Monday, sell Thursday across non-equity futures.

Paper: Kuria, A. M. and Riro, G. K. (2013), "Stock Market Anomalies: A Study of
Seasonal Effects on Average Returns of Nairobi Securities Exchange", Research
Journal of Finance and Accounting 4(7), 207-214.

Rules (meta.json "rules"):
1. Trade seven futures (ZN=F, GC=F, CL=F, HG=F, ZC=F, 6E=F, 6J=F), each with a
   long notional weight of 1/7 of NAV when the position is on, for a gross
   exposure of 1.0 (our choice of markets and weighting).
2. The position is long only: buy at Monday's close and sell at Thursday's close,
   so it earns the Tuesday, Wednesday and Thursday returns.
3. Orders fill at the next session's close, so decide daily from the weekday of
   the decision date (our choice of implementation). On a Friday, Monday or
   Tuesday, set each weight to 1/7 if no position is held, and otherwise return
   no change. A normal week's entry is decided on Friday and fills at Monday's
   close. If Friday was a holiday, the Monday decision enters at Tuesday's close.
4. On a Wednesday or Thursday, set all weights to 0 if a position is held, and
   otherwise return no change. A normal week's exit is decided on Wednesday and
   fills at Thursday's close. The portfolio is then flat until the next entry,
   about 40% of sessions, and uninvested capital earns nothing.

Implementation notes
* The weekday is that of the last date in the price window (Monday = 0).
* "Position held" means any non-zero current position in ctx.holdings. Holdings
  are left to drift and are not rebalanced back to 1/7.
* A market with no valid price at entry gets weight 0; the others stay at 1/7.
* If the first decision falls on a Wednesday or Thursday, the portfolio stays flat.
* Holidays need no special handling: orders follow the decision date's weekday.
* Only the latest row is used, so the lookback is short.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_WEEKDAYS = (4, 0, 1)  # Friday, Monday, Tuesday
EXIT_WEEKDAYS = (2, 3)      # Wednesday, Thursday
SLICE = 1.0 / 7.0


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F", "HG=F", "ZC=F", "6E=F", "6J=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        weekday = prices.index[-1].day_of_week
        held = any(w != 0.0 for w in ctx.holdings.values())

        if weekday in ENTRY_WEEKDAYS and not held:
            close = prices.iloc[-1]
            return {t: (SLICE if np.isfinite(close[t]) else 0.0) for t in self.universe}

        if weekday in EXIT_WEEKDAYS and held:
            return {t: 0.0 for t in self.universe}

        return None
