"""European ex-dividend season spread (Europe vs US).

Paper: Ducret, R., Eugster, N., Pérignon, C. and Weisskopf, J.-P. (2026),
"Price pressure around the ex-dividend date: Evidence from a period of dividend
scarcity", Journal of Behavioral and Experimental Finance.
doi:10.1016/j.jbef.2026.101295

Rules (meta.json "rules"):
1. Decide on each session (daily rebalance). The strategy is in a position only
   when the current date is on or after 1 April and on or before 31 May of the
   year.
2. Inside the window, target weights are +0.5 for VGK and -0.5 for SPY. Outside
   the window, both weights are 0 (flat, cash earns nothing).
3. The strategy is therefore in the market about 2 of 12 months, and flat the
   rest of the time.
4. No other signal, stop or scaling is used. Trades fill at the next session's
   close under the engine's standard cost.

Implementation notes
* "In the window" means the decision date's calendar month is April or May.
  Because orders fill at the next session's close, the position opens at the
  close of the session after the first April session that is decided on, and
  closes at the close of the first June session.
* The rules are an entry/exit schedule, so the spread is entered once at the
  targets and then held (return None) until the window ends; it is not
  rebalanced back to +0.5/-0.5 every day as the legs drift. Outside the window
  the strategy returns None when already flat, and all zeros otherwise.
* If only one leg is somehow held inside the window, both legs are reset to
  their targets.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_MONTHS = (4, 5)  # April and May
LONG_LEG = "VGK"
SHORT_LEG = "SPY"
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["VGK", "SPY"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        in_window = ctx.date.month in WINDOW_MONTHS
        held = {t for t, w in ctx.holdings.items() if w != 0.0}

        if in_window:
            if held == {LONG_LEG, SHORT_LEG}:
                return None
            return {LONG_LEG: LEG_WEIGHT, SHORT_LEG: -LEG_WEIGHT}

        if not held:
            return None
        return {LONG_LEG: 0.0, SHORT_LEG: 0.0}
