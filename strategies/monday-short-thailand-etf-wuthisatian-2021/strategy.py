"""Short Thai equities on Mondays (THD).

Paper: Wuthisatian, R. (2021), "An examination of calendar anomalies: evidence
from the Thai stock market", Journal of Economic Studies.
doi:10.1108/jes-06-2020-0298

Rules (meta.json "rules"):
1. Trade only THD. The position is either -100% of NAV (short) or 0 (cash).
2. The engine fills each order at the next session's close, so the position must
   be set one session before the Monday return it is meant to capture. The
   Monday return is the move from Friday's close to Monday's close.
3. On each Thursday session (decision date), set the target weight of THD to
   -1.0. It fills at Friday's close.
4. On each Friday session, set the target weight to 0.0. It fills at Monday's
   close, so the short earns exactly the Friday-close to Monday-close return.
5. On every other weekday, hold weight 0.0. If a holiday shifts the calendar,
   use the session before the last session of the week as the
   Thursday-equivalent decision and the last session of the week as the
   Friday-equivalent. Treat the Monday as the first session of the next week.
6. If Thursday is not followed by a Friday session before the weekend (for
   example a Friday holiday), skip the trade that week.
7. Uninvested capital sits in cash earning nothing. The strategy is out of the
   market about 80% of the time.

Implementation notes
* Rules 5 and 6 overlap when Friday is a holiday; the more specific rule 6 wins.
  So the short is set on the session immediately before the week's last
  session, and only when that last session is a Friday:
  - a Thursday that is not the last session of its week (Friday is open) -> -1;
  - a Wednesday whose Thursday is an NYSE holiday and that is not the last
    session of its week (Friday is open) -> -1 (Thursday-equivalent);
  - every other session -> 0 (this includes the Friday-equivalent exit).
* The contract gives no calendar of future sessions, so a Thursday NYSE closure
  is recognised from the published holiday rules: New Year's Day, Juneteenth
  (from 2022), Independence Day and Christmas when they fall on a Thursday,
  Thanksgiving (fourth Thursday of November), plus the announced special
  closure of 2025-01-09. An unscheduled future Thursday closure would be missed
  (that week would simply be skipped).
* A Monday holiday needs no special handling: the Friday exit order fills at
  the next session's close (the first session of the next week).
* Prices are not used; lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "THD"
SHORT_WEIGHT = -1.0
THURSDAY = 3
WEDNESDAY = 2
SPECIAL_THURSDAY_CLOSURES = {pd.Timestamp("2025-01-09")}


def _is_thursday_holiday(day: pd.Timestamp) -> bool:
    """True if ``day`` (a Thursday) is a scheduled NYSE closure."""
    if day.day_of_week != THURSDAY:
        return False
    if day in SPECIAL_THURSDAY_CLOSURES:
        return True
    m, d = day.month, day.day
    if (m, d) in {(1, 1), (7, 4), (12, 25)}:
        return True
    if (m, d) == (6, 19) and day.year >= 2022:
        return True
    if m == 11 and 22 <= d <= 28:  # fourth Thursday of November
        return True
    return False


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = pd.Timestamp(ctx.date).normalize()
        weekday = today.day_of_week
        thursday_equivalent = not ctx.is_week_end and (
            weekday == THURSDAY
            or (weekday == WEDNESDAY
                and _is_thursday_holiday(today + pd.Timedelta(days=1)))
        )
        if thursday_equivalent:
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
