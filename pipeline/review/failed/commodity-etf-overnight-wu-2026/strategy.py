"""Commodity ETFs: long overnight, daytime reversal.

Paper: Wu, Z. and Pinsky, E. (2026), "Overnight and Daytime Returns in Commodity
ETFs: Do Session Anomalies Survive Trading Costs and Multiple Testing?",
Commodities 5. doi:10.3390/commodities5040026

Rules (meta.json "rules"):
1. Universe: DBA, DBB, DBC, DBE, DBO, DBP, GLD, SLV and USO. Each fund is
   handled independently with its own signal.
2. Overnight leg: every trading day, decide one minute before the close (order
   fills at the close) to be long every fund, and hold that position until the
   next session's open.
3. Daytime leg: at each close, compute each fund's daytime return for that day
   (close divided by open, minus 1). Decide then, filling at the next session's
   open, to hold the opposite sign of that return during the next day's session:
   short after an up day, long after a down day. The position is held from that
   open to that close. The overnight return is not part of this signal.
4. If a fund's previous daytime return is exactly zero, or cannot be computed,
   its daytime position is zero (cash).
5. Sizing: each fund gets one ninth of NAV (our choice), so its weight is +1/9 or
   -1/9 (or 0), reset to target at every open and close. There is no volatility
   scaling, filter or stop. Gross exposure is at most 1.

Implementation notes
* Two decisions per session. "close-1" fills at the close and opens the overnight
  long. "close" fills at the next session's open and replaces it with the daytime
  position. Both follow early closes.
* One daily bar per session gives the open and close. At "close" today's bar is
  complete; both prices are from the same day, so splits do not affect the signal.
* The full target vector is returned at both times, so weights are reset to
  target at every open and close.
* At "close-1" today's bar is not yet complete. "Every fund" is read as every
  fund with a close somewhere in the window.
* A fund with no bar today gets weight 0 at the "close" decision.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 9.0


class Strategy(BaseStrategy):
    universe = ["DBA", "DBB", "DBC", "DBE", "DBO", "DBP", "GLD", "SLV", "USO"]
    rebalance = "I"
    decision_times = ["close-1", "close"]
    bar = "1Day"
    fields = ["open", "close"]
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        opens = prices["open"]
        closes = prices["close"]

        if not ctx.is_close:
            # Overnight leg: long every fund.
            return {t: (SLICE if closes[t].notna().any() else 0.0) for t in self.universe}

        # Daytime leg for the next session: fade today's open-to-close move.
        target = {t: 0.0 for t in self.universe}
        if len(prices) == 0 or prices.index[-1].date() != ctx.time.date():
            return target
        for t in self.universe:
            day_open = float(opens[t].iloc[-1])
            day_close = float(closes[t].iloc[-1])
            if not (np.isfinite(day_open) and np.isfinite(day_close)) or day_open <= 0.0:
                continue
            daytime_return = day_close / day_open - 1.0
            if daytime_return > 0.0:
                target[t] = -SLICE
            elif daytime_return < 0.0:
                target[t] = SLICE
        return target
