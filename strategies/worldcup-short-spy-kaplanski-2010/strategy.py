"""FIFA World Cup effect: short the US market during the tournament window.

Paper: Kaplanski, G. and Levy, H. (2010), "Exploitable Predictable
Irrationality: The FIFA World Cup Effect on the U.S. Stock Market", Journal of
Financial and Quantitative Analysis. doi:10.1017/s0022109010000153

Rules (meta.json "rules"):
1. Hard-coded World Cup start and final dates: 2018-06-14 to 2018-07-15, and
   2022-11-20 to 2022-12-18. Earlier editions may be included for warm-up
   (2014-06-12 to 2014-07-13).
2. The effect window for each tournament runs from 10 trading sessions before
   the first match through the final date, inclusive. This is an assumption.
3. Run on a daily rebalance. On each decision date, if the date falls inside a
   window, the target weight is -1.0 in SPY (short). Otherwise the target is 0
   (all cash).
4. Because trades fill at the next session's close, the short opens one session
   after the first in-window decision date and closes one session after the
   first out-of-window date. Cash earns nothing.
5. The strategy is out of the market except during the windows, which cover
   well under 10% of the time.

Implementation notes
* The window start lies before the first match, i.e. in the future when it must
  be recognised, and ``prices`` only reaches the decision date. So "10 trading
  sessions before the first match" is computed with a weekday calendar:
  t is in the window when the number of weekdays in [t, first match) is at most
  10 and t <= final. The 10th session back is the window's first day
  (2014-05-29, 2018-05-31, 2022-11-07). No NYSE holiday falls inside those
  10-weekday spans, so the weekday count equals the session count here.
* Inside a window, once the short is on it is held as it drifts (return None)
  rather than reset to exactly -1.0 every session, so no daily rebalancing
  costs are paid; it is entered at -1.0. Outside a window the target is 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
SHORT_WEIGHT = -1.0
SESSIONS_BEFORE = 10
TOURNAMENTS = [
    ("2014-06-12", "2014-07-13"),
    ("2018-06-14", "2018-07-15"),
    ("2022-11-20", "2022-12-18"),
]


def _in_window(day: np.datetime64) -> bool:
    for start, final in TOURNAMENTS:
        first_match = np.datetime64(start, "D")
        last_day = np.datetime64(final, "D")
        if day > last_day:
            continue
        if day >= first_match:
            return True
        if int(np.busday_count(day, first_match)) <= SESSIONS_BEFORE:
            return True
    return False


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        day = np.datetime64(ctx.date.date(), "D")
        held = float(ctx.holdings.get(TICKER, 0.0))
        if _in_window(day):
            if held < 0.0:
                return None
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
