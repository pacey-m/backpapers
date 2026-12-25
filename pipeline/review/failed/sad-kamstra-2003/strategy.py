"""Seasonal affective disorder cycle: Sweden (EWD) versus Australia (EWA).

Paper: Kamstra, M. J., Kramer, L. A. and Levi, M. D. (2003), "Winter Blues: A SAD
Stock Market Cycle", American Economic Review 93(1), 324-343.
doi:10.1257/000282803321455322

Rules (meta.json "rules"):
1. Dark-season calendar: the northern autumn and winter runs from 21 September
   to 20 March inclusive. All other dates, 21 March to 20 September, are the
   northern spring and summer (the southern autumn and winter).
2. On each session d, take the date x that is two weekdays after d (Monday to
   Friday, ignoring exchange holidays). Orders decided on d fill at the next
   session's close, so x approximates the first day whose return the new
   position earns.
3. If x falls from 21 September to 20 March, the target is +100% EWD and -100% EWA.
4. If x falls from 21 March to 20 September, the target is -100% EWD and +100% EWA.
5. Trade to the target when its direction differs from the direction computed
   for the previous session (the two switches a year), on the first session of
   each calendar month (to restore the 100% / 100% sizes), and when no position
   is held yet. On all other sessions make no change.
6. Gross exposure is 200% and net exposure is zero at each reset. The strategy
   is always in the market as a pair, and any remaining capital is uninvested.

Implementation notes
* The "previous session" is the previous row of ``prices``; its direction is
  recomputed with the same two-weekday lead, so no state is kept.
* The first session of a calendar month is ``ctx.session_of_month == 1``.
* "No position is held yet" means ``ctx.holdings`` is empty.
* "No change" is returned as ``None``, so the legs drift between resets.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LEG = "EWD"
SHORT_LEG = "EWA"
LEG_SIZE = 1.0
LEAD_WEEKDAYS = 2
DARK_START = (9, 21)  # (month, day), inclusive
DARK_END = (3, 20)    # (month, day), inclusive


def _direction(session: pd.Timestamp) -> float:
    """+1 = long EWD / short EWA (dark season), -1 = the reverse."""
    day = session.to_datetime64().astype("datetime64[D]")
    ahead = pd.Timestamp(np.busday_offset(day, LEAD_WEEKDAYS, roll="backward"))
    month_day = (ahead.month, ahead.day)
    dark = month_day >= DARK_START or month_day <= DARK_END
    return 1.0 if dark else -1.0


class Strategy(BaseStrategy):
    universe = ["EWD", "EWA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        direction = _direction(prices.index[-1])
        switched = len(prices) > 1 and direction != _direction(prices.index[-2])
        month_start = ctx.session_of_month == 1

        if not (switched or month_start or not ctx.holdings):
            return None

        return {LONG_LEG: direction * LEG_SIZE, SHORT_LEG: -direction * LEG_SIZE}
