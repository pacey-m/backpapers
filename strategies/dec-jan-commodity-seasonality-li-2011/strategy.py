"""December-January dollar seasonality in commodity futures.

Paper: Li, B., Liu, B., Bianchi, R. J. and Su, J.-J. (2011), "Monthly
seasonality in currency returns: 1972-2010". http://hdl.handle.net/10072/42725
(The paper studies currencies; applying its pattern to commodity futures is an
extension of it.)

Rules (meta.json "rules"):
1. Universe: the front-month futures GC=F, SI=F, HG=F, PL=F, CL=F, HO=F, ZC=F
   and ZS=F. The strategy is evaluated every session.
2. The switch session of November, December and January is the second-to-last
   NYSE session of that month, so that the order fills at the close of the
   month's last session. A date d in one of these months is the switch session
   or later if at most one trading day remains in the month after d. Count the
   remaining trading days as the Monday-to-Friday calendar dates after d within
   the same month, excluding US Thanksgiving in November (the Thursday falling
   on the 22nd to 28th).
3. Desired state on date d is long from the November switch session (inclusive)
   until the December switch session (exclusive).
4. Desired state is short from the December switch session (inclusive) until the
   January switch session (exclusive). This includes all of January before its
   switch session.
5. Desired state is flat at all other times: from the January switch session
   (inclusive) until the November switch session (exclusive).
6. Long state: weight +1/8 in each of the eight futures (gross exposure 100% of
   NAV). Short state: weight -1/8 in each. Flat state: all weights zero.
7. Trade only when the desired state differs from the direction of the current
   positions (long, short or none). Otherwise return no change and let the
   positions drift, with no rebalancing inside a holding period.
8. The strategy is expected to be out of the market about ten months of each
   year.

Implementation notes
* The desired state depends on the decision date alone (calendar arithmetic).
* The direction of the current positions is the sign of the summed holdings
  (all eight are opened and closed together, on the same side).
* Comparing the state with the holdings also means that a backtest starting
  inside a holding window enters the right position on its first call.
* Rule 8 describes the expected behaviour and needs no code of its own.
* Weights are always 1/8 per future, as rule 6 says; the engine supplies a
  price for every instrument on every session.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLOT = 1.0 / 8.0
LONG, FLAT, SHORT = 1, 0, -1
SWITCH_DAYS_LEFT = 1


def _trading_days_left(date: pd.Timestamp) -> int:
    """Weekdays after ``date`` in its month, excluding US Thanksgiving."""
    count = 0
    for day in range(date.day + 1, date.days_in_month + 1):
        weekday = date.replace(day=day).day_of_week
        thanksgiving = date.month == 11 and weekday == 3 and 22 <= day <= 28
        if weekday < 5 and not thanksgiving:
            count += 1
    return count


def _desired_state(date: pd.Timestamp) -> int:
    """LONG, SHORT or FLAT for the decision date."""
    if date.month not in (11, 12, 1):
        return FLAT
    switched = _trading_days_left(date) <= SWITCH_DAYS_LEFT
    if date.month == 11:
        return LONG if switched else FLAT
    if date.month == 12:
        return SHORT if switched else LONG
    return FLAT if switched else SHORT


class Strategy(BaseStrategy):
    universe = ["GC=F", "SI=F", "HG=F", "PL=F", "CL=F", "HO=F", "ZC=F", "ZS=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        state = _desired_state(ctx.date)
        net = sum(ctx.holdings.values())
        current = LONG if net > 0 else SHORT if net < 0 else FLAT
        if state == current:
            return None
        return {t: state * SLOT for t in self.universe}
