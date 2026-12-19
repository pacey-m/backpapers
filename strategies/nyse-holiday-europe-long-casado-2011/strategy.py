"""Long Europe over NYSE-only holidays after an up US day.

Paper: Casado, J., Muga, L. and Santamaria Aquilue, R. (2011), "The effect of
US holidays on the European markets: when the cat's away...", Accounting and
Finance. doi:10.1111/j.1467-629x.2011.00460.x

Rules (meta.json "rules"):
1. Holiday detection: a US-only holiday is a weekday that is missing between two
   consecutive NYSE sessions. Exclude Good Friday, 25 December and 1 January,
   because European exchanges are also closed. The remaining holidays are MLK
   Day, Presidents Day, Memorial Day, Juneteenth, Independence Day, Labor Day
   and Thanksgiving.
2. Let D be the last NYSE session before such a holiday. The strategy decides at
   'close-1' (15:59 ET) on D, using 1-minute data.
3. Signal: if SPY's price at 15:59 on D is above SPY's previous session close,
   i.e. the US day return is positive, buy VGK with weight +1.0. Otherwise stay
   flat.
4. The order fills one minute later, at the close of D. Hold VGK through the
   holiday.
5. Exit: at 'close-1' on the next NYSE session after the holiday (D+1), set the
   weight to 0. It fills at that session's close.
6. Be flat at all other times. SPY is never traded, so its weight is always 0.
7. The strategy is expected to be in the market only about 7 sessions a year,
   and only after up days.

Implementation notes
* The engine does not pass future session dates, so the missing weekdays after
  D are found from the NYSE holiday rules (published in advance): New Year,
  MLK Day, Presidents Day, Good Friday, Memorial Day, Juneteenth (from 2022),
  Independence Day, Labor Day, Thanksgiving and Christmas, with NYSE weekend
  observance (Sat -> Fri, Sun -> Mon; a Saturday 1 January is not observed).
  Known one-off closures (2012-10-29/30, 2018-12-05, 2025-01-09) are listed
  explicitly and count as US-only holidays (extraction notes); a future
  unannounced closure cannot be anticipated.
* D qualifies when the run of missing weekdays right after D contains at least
  one US-only holiday. Good Friday and Christmas / New Year (including their
  observed days, e.g. 26 December or 2 January) are the excluded holidays, as
  rule 1's list of remaining holidays implies.
* Decision at "close-1" with 1-minute bars: the last bar ends at 15:59 (12:59
  on early-close days), which is "SPY's price at 15:59". The previous session
  close is the last bar of the previous day in the window.
* If VGK is held at a decision that is not a qualifying entry, it is closed
  (the exit at D+1). If D+1 is itself a qualifying D with an up US day, the
  exit and the new entry net to holding +1.0. Otherwise return None.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 1.0
ONE_OFF_CLOSURES = [(2012, 10, 29), (2012, 10, 30), (2018, 12, 5), (2025, 1, 9)]


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)
    return last - pd.Timedelta(days=(last.day_of_week - weekday) % 7)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _easter(year: int) -> pd.Timestamp:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    month = (h + l_ - 7 * m + 114) // 31
    day = (h + l_ - 7 * m + 114) % 31 + 1
    return pd.Timestamp(year=year, month=month, day=day)


def _holidays(year: int) -> tuple[set[pd.Timestamp], set[pd.Timestamp]]:
    """(US-only holidays, holidays also closed in Europe) for a year."""
    us_only = {
        _nth_weekday(year, 1, 0, 3),                       # MLK Day
        _nth_weekday(year, 2, 0, 3),                       # Presidents Day
        _last_weekday(year, 5, 0),                         # Memorial Day
        _observed(pd.Timestamp(year=year, month=7, day=4)),  # Independence Day
        _nth_weekday(year, 9, 0, 1),                       # Labor Day
        _nth_weekday(year, 11, 3, 4),                      # Thanksgiving
    }
    if year >= 2022:
        us_only.add(_observed(pd.Timestamp(year=year, month=6, day=19)))
    for y, m, d in ONE_OFF_CLOSURES:
        if y == year:
            us_only.add(pd.Timestamp(year=y, month=m, day=d))
    excluded = {
        _easter(year) - pd.Timedelta(days=2),                 # Good Friday
        _observed(pd.Timestamp(year=year, month=12, day=25)),  # Christmas
    }
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != 5:
        excluded.add(_observed(new_year))
    return us_only, excluded


def _before_us_holiday(day: pd.Timestamp) -> bool:
    """True if the missing weekdays right after session `day` include a US-only holiday."""
    us_only, closed = set(), set()
    for y in (day.year, day.year + 1):
        u, e = _holidays(y)
        us_only |= u
        closed |= u | e
    nxt = day + pd.Timedelta(days=1)
    found = False
    while True:
        while nxt.day_of_week >= 5:
            nxt = nxt + pd.Timedelta(days=1)
        if nxt not in closed:
            return found
        found = found or nxt in us_only
        nxt = nxt + pd.Timedelta(days=1)


class Strategy(BaseStrategy):
    universe = ["SPY", "VGK"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Min"
    fields = ["close"]
    lookback = 900

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        today = pd.Timestamp(year=ctx.date.year, month=ctx.date.month, day=ctx.date.day)
        held = ctx.holdings.get("VGK", 0.0) != 0.0

        enter = False
        if _before_us_holiday(today):
            spy = prices["SPY"].dropna()
            days = spy.index.normalize()
            bar_days = pd.DatetimeIndex(
                [pd.Timestamp(year=t.year, month=t.month, day=t.day) for t in days]
            )
            today_bars = spy[bar_days == today]
            prev_bars = spy[bar_days < today]
            if len(today_bars) > 0 and len(prev_bars) > 0:
                enter = float(today_bars.iloc[-1]) > float(prev_bars.iloc[-1])

        if enter:
            return {"VGK": WEIGHT, "SPY": 0.0}
        if held:
            return {"VGK": 0.0, "SPY": 0.0}
        return None
