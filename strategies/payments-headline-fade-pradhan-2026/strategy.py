"""Payment-stock headline gain fade.

Paper: Pradhan, S. (2026), "Protocol Design and the Re-pricing of Payment Firms:
Heterogeneous Evidence from Six Agentic-commerce Announcements", SSRN.
doi:10.2139/ssrn.7774598

Rules (meta.json "rules"):
1. Each session compute the basket return as the equal-weighted mean of the
   daily close-to-close returns of V, MA, AXP, PYPL, XYZ, FIS and GPN, using
   whichever of them have prices.
2. Abnormal return A_t = basket return minus SPY return on day t.
3. Compute sd as the standard deviation of A over the previous 60 sessions
   (excluding day t).
4. Entry: if no position is open and A_t > 2 * sd, open a position at that
   decision. Target weights are -0.5 spread equally across the available basket
   stocks (about -0.0714 each with seven names) and +0.5 in SPY.
5. Exit: hold for 3 sessions after entry (use the entry date), then set all
   weights to 0. Return no change while holding.
6. While no position is open, hold 0 in everything (cash). The strategy is
   expected to be in cash most of the time.
7. No entry is allowed on a day when the previous position is being closed.

Implementation notes
* "Open position" is read from ctx.holdings (any non-zero holding).
* The holding period uses ctx.sessions_held, counted from the session the
  position was opened (the fill session). The exit decision is made once
  sessions_held >= 3 (taking the largest count over held tickers); like every
  order it fills at the next session's close.
* sd is the sample standard deviation (ddof=1) of the 60 abnormal returns
  before day t. With fewer than 60 valid values (or sd not positive), no entry.
* "Available" basket stocks are those with a finite close-to-close return on
  day t; the -0.5 short is split equally among them. If none is available,
  there is no entry.
* On days with no entry and no exit the method returns None (no trade).
* lookback = 80 sessions comfortably covers the 62 closes needed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BASKET = ["V", "MA", "AXP", "PYPL", "XYZ", "FIS", "GPN"]
HEDGE = "SPY"
SD_WINDOW = 60
THRESHOLD = 2.0
HOLD_SESSIONS = 3
SHORT_GROSS = 0.5
HEDGE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["V", "MA", "AXP", "PYPL", "XYZ", "FIS", "GPN", "SPY"]
    rebalance = "D"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = [t for t, w in ctx.holdings.items() if w != 0.0]

        # Position open: exit after the holding period, otherwise no change.
        if held:
            sessions = max(ctx.sessions_held(t, prices) for t in held)
            if sessions >= HOLD_SESSIONS:
                return {t: 0.0 for t in self.universe}  # no entry on an exit day
            return None

        if len(prices) < SD_WINDOW + 2:
            return None

        rets = prices / prices.shift(1) - 1.0
        basket = rets[BASKET].mean(axis=1, skipna=True)
        abnormal = basket - rets[HEDGE]

        a_t = abnormal.iloc[-1]
        past = abnormal.iloc[-(SD_WINDOW + 1):-1].dropna()
        if len(past) < SD_WINDOW or not np.isfinite(a_t):
            return None
        sd = float(past.std(ddof=1))
        if not math.isfinite(sd) or sd <= 0.0:
            return None

        if float(a_t) > THRESHOLD * sd:
            last = rets[BASKET].iloc[-1]
            available = [t for t in BASKET if np.isfinite(last[t])]
            if not available:
                return None
            each = -SHORT_GROSS / len(available)
            out = {t: 0.0 for t in self.universe}
            for t in available:
                out[t] = float(each)
            out[HEDGE] = HEDGE_WEIGHT
            return out

        return None
