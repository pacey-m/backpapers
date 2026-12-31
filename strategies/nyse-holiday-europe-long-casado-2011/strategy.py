"""European equities over US market holidays.

Paper: Casado, J., Muga, L. and Santamaria, R. (2013), "The effect of US holidays
on the European markets: when the cat's away...", Accounting and Finance.
doi:10.1111/j.1467-629x.2011.00460.x

Rules (meta.json "rules"):
1. Event days: the six US holidays on which the NYSE is closed but European
   markets are generally open: Martin Luther King Day (third Monday of January),
   Presidents' Day (third Monday of February), Memorial Day (last Monday of May),
   Independence Day (4 July; if it falls on a Saturday the closure is Friday
   3 July, if on a Sunday it is Monday 5 July (our choice)), Labor Day (first
   Monday of September) and Thanksgiving (fourth Thursday of November). No other
   closures (Good Friday, Juneteenth, New Year, Christmas, special closures)
   count.
2. Signal: on the last NYSE session before an event day (the first weekday after
   that session is the holiday), compute SPY's return from the previous session's
   close to its price at one minute before today's close. Trade only if this
   return is strictly greater than zero; otherwise stay entirely in cash for this
   holiday.
3. Entry: when the signal is positive, decide one minute before the close on that
   pre-holiday session, so the order fills at the close, and buy the European
   ETFs long.
4. Exit: sell everything at the first decision time of the next NYSE session
   after the holiday (decide at 09:31 US Eastern, fill one minute later) (our
   choice of time, because the ETFs cannot be sold at the European close on the
   holiday).
5. Weights: 20% of NAV in each of EWQ, EWG, FEZ, EWU and EWP (equal weighting is
   our choice; no leverage). SPY always has weight 0.
6. Only markets open on the holiday are traded: UK markets are closed on the last
   Monday of May, so for Memorial Day EWU gets weight 0 and its 20% stays in cash
   (the other four stay at 20% each).
7. At all other times the portfolio is entirely in cash. It is invested only
   around at most six holidays a year, so it is expected to be out of the market
   well over 90% of the time.

Implementation notes
* 1-minute bars with two decision times, "09:31" and "close-1". On early-close
  days "close-1" is one minute before the early close.
* The holiday is found from the calendar date alone: the first weekday after the
  current session is tested against the six holiday definitions.
* SPY's signal price is its latest bar of today's session at the decision time;
  the previous close is its last bar of an earlier session.
* "No price at the decision time" is read as no bar for the ETF in today's
  session so far. Such an ETF gets weight 0 and its 20% is not redistributed.
* lookback = 400 one-minute bars covers today's session (at most 389 bars at
  close-1) and reaches back to the previous session's close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

EUROPE = ["EWQ", "EWG", "FEZ", "EWU", "EWP"]
SIGNAL = "SPY"
SLICE = 0.20
EXIT_HOUR = 9
EXIT_MINUTE = 31
UK_TICKER = "EWU"

MONDAY = 0
THURSDAY = 3
FRIDAY = 4


def _is_event_day(day: pd.Timestamp) -> bool:
    """True if ``day`` is one of the six US-only NYSE holidays."""
    month, dom, dow = day.month, day.day, day.day_of_week
    if month in (1, 2):
        return dow == MONDAY and 15 <= dom <= 21
    if month == 5:
        return dow == MONDAY and dom >= 25
    if month == 7:
        return (
            (dom == 4 and dow <= FRIDAY)
            or (dom == 3 and dow == FRIDAY)
            or (dom == 5 and dow == MONDAY)
        )
    if month == 9:
        return dow == MONDAY and dom <= 7
    if month == 11:
        return dow == THURSDAY and 22 <= dom <= 28
    return False


class Strategy(BaseStrategy):
    universe = ["EWQ", "EWG", "FEZ", "EWU", "EWP", "SPY"]
    rebalance = "I"
    decision_times = ["09:31", "close-1"]
    bar = "1Min"
    fields = ["close"]
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        flat = {t: 0.0 for t in self.universe}
        # Sell whatever is held; otherwise leave the all-cash book alone.
        no_entry = flat if ctx.holdings else None

        now = ctx.time
        if now.hour == EXIT_HOUR and now.minute == EXIT_MINUTE:
            return no_entry

        today = pd.Timestamp(year=now.year, month=now.month, day=now.day)
        days_ahead = 3 if today.day_of_week == FRIDAY else 1
        next_weekday = today + pd.Timedelta(days=days_ahead)
        if not _is_event_day(next_weekday):
            return no_entry

        dates = prices.index.normalize()
        is_today = dates == dates[-1]
        session = prices.loc[is_today]
        earlier = prices.loc[~is_today]

        spy_now = session[SIGNAL].dropna()
        spy_before = earlier[SIGNAL].dropna()
        if spy_now.empty or spy_before.empty:
            return no_entry
        spy_return = float(spy_now.iloc[-1]) / float(spy_before.iloc[-1]) - 1.0
        if not spy_return > 0.0:
            return no_entry

        uk_closed = next_weekday.month == 5  # Memorial Day: UK bank holiday
        target = dict(flat)
        for ticker in EUROPE:
            if uk_closed and ticker == UK_TICKER:
                continue
            if session[ticker].notna().any():
                target[ticker] = SLICE
        return target
