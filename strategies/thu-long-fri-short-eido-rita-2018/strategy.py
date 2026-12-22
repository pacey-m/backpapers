"""Indonesia Thursday-long, Friday-short weekday spread (EIDO).

Paper: Rita, M. R., Wahyudi, S. and Muharam, H. (2018), "Bad Friday, Monday
Effect and Political Issue: Application of ARCH-GARCH Model to Analyze Seasonal
Pattern of Stock Return", International Journal of Engineering & Technology
7(3.30), 38-47. doi:10.14419/ijet.v7i3.30.18152

Rules (meta.json "rules"):
1. Instrument: EIDO only; weights are fractions of NAV and the rebalance is daily.
2. The engine fills each decision at the next session's close, so decisions are
   made one session ahead of the day being held.
3. On a Tuesday decision date, set the EIDO weight to +1.0 (the position is
   entered at Wednesday's close and earns Thursday's close-to-close return).
4. On a Wednesday decision date, set the weight to -1.0 (the position flips at
   Thursday's close and earns Friday's close-to-close return).
5. On Monday and Thursday decision dates, set the weight to 0 (flat; the
   Thursday decision closes the short at Friday's close).
6. On a Friday decision date, set the weight to 0.
7. If a session is missing (holiday), use the calendar weekday of the decision
   date. Skip the rule for any week where the expected next session is not the
   following weekday and hold 0.

Implementation notes
* The weekday is ctx.date's calendar weekday (Monday = 0).
* Rule 7 is read literally: on a Tuesday (Wednesday) decision date, if the next
  calendar day, Wednesday (Thursday), is not an NYSE session, the weight is 0
  instead of +1 (-1). Only the session right after the decision date is checked.
* The NYSE calendar is published in advance, so checking whether tomorrow is a
  session is not look-ahead. A Wednesday or Thursday can only be an NYSE
  full-day holiday on its actual date (observed shifts land on a Friday or a
  Monday), so the check covers: New Year's Day (1 Jan), Juneteenth (19 Jun, from
  2022), Independence Day (4 Jul), Christmas (25 Dec), Thanksgiving (fourth
  Thursday of November) and the special closures since the warm-up start
  (2018-12-05 for President Bush, 2025-01-09 for President Carter). Unscheduled
  future closures are not known in advance and are not covered.
* Flat days return 0.0, which trades nothing when already flat. ``prices`` is
  not used; lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
LONG_WEIGHT = 1.0    # Tuesday decision -> long over Thursday
SHORT_WEIGHT = -1.0  # Wednesday decision -> short over Friday
TUESDAY = 1
WEDNESDAY = 2
SPECIAL_CLOSURES = {pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09")}


def _is_midweek_holiday(day: pd.Timestamp) -> bool:
    """True if ``day`` (a Wednesday or Thursday) is an NYSE full-day holiday."""
    md = (day.month, day.day)
    if md in {(1, 1), (7, 4), (12, 25)}:
        return True
    if md == (6, 19) and day.year >= 2022:
        return True
    if day.month == 11 and day.day_of_week == 3 and 22 <= day.day <= 28:
        return True
    return day.normalize() in SPECIAL_CLOSURES


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        date = pd.Timestamp(ctx.date)
        weekday = date.day_of_week
        if weekday == TUESDAY:
            target = LONG_WEIGHT
        elif weekday == WEDNESDAY:
            target = SHORT_WEIGHT
        else:
            return {TICKER: 0.0}
        next_day = date.normalize() + pd.Timedelta(days=1)
        if _is_midweek_holiday(next_day):
            return {TICKER: 0.0}
        return {TICKER: float(target)}
