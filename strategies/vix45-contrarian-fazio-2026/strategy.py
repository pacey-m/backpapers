"""Buy the Panic: contrarian long SPY after the VIX closes above 45.

Paper: Fazio, P. L. and Spohn, D. (2026), "Predictive Signals from VIX Spikes:
A Comparative Study of Linear, Logistic, and GARCH-Based Return Forecasting
Models", Preprints.org. doi:10.20944/preprints202602.1048.v1

Rules (meta.json "rules"):
1. Decide each day on the closing values of ^VIX and SPY (signal-only ^VIX has
   weight 0).
2. Entry: if the strategy is flat and the ^VIX close is above 45, set SPY weight
   to +1.0 (executed at the next session's close).
3. Hold: keep SPY at +1.0 for 63 sessions from the entry date (about three
   months); on days in between return 'no change'.
4. Re-entry/extension: if the ^VIX close is still above 45 when the 63 sessions
   end, stay long for another 63 sessions counted from the latest session with
   VIX above 45; otherwise exit to 100% cash (weight 0).
5. Cash earns nothing. No shorting. The strategy is expected to be out of the
   market most of the time.

Implementation notes
* Rule 4 is read literally: the VIX is checked only when a 63-session holding
  window ends. If it closes above 45 that day, that day is the latest session
  with VIX above 45, so a new 63-session window starts from it. A position
  still held after its first window must have been extended at every earlier
  check, so the windows end exactly at 63, 126, 189, ... sessions after entry.
  The strategy therefore exits when ctx.sessions_held(SPY) is a positive
  multiple of 63 and the VIX close is not above 45. A VIX close above 45 in the
  middle of a window does not extend it (the extraction notes suggested
  tracking every such day; the rules only describe the check at the window's
  end, which is the simpler reading).
* The 63 sessions are counted from the session the position was opened (the
  execution session in ctx.entry_date). The exit order is decided on the 63rd
  session and fills at the next session's close.
* The position is read from ctx.holdings. A missing (NaN) VIX or SPY close
  means no action that day.
* ^VIX is never traded: it is left out of the returned weights (weight 0).
* lookback = 500 sessions, so ctx.sessions_held counts correctly for any
  position shorter than about two years.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
SPY = "SPY"
VIX_THRESHOLD = 45.0
HOLD_SESSIONS = 63
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["^VIX", "SPY"]
    rebalance = "D"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        vix = float(prices[VIX].iloc[-1])
        spy = float(prices[SPY].iloc[-1])
        if not (math.isfinite(vix) and math.isfinite(spy)):
            return None

        held = ctx.holdings.get(SPY, 0.0) != 0.0
        if not held:
            if vix > VIX_THRESHOLD:
                return {SPY: WEIGHT}
            return None

        n = ctx.sessions_held(SPY, prices)
        if n > 0 and n % HOLD_SESSIONS == 0 and not vix > VIX_THRESHOLD:
            return {SPY: 0.0}
        return None
