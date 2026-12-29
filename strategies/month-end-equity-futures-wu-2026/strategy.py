"""Month-end window in US equity index futures (our extension of a Treasury rule).

Paper: Wu, A. (2026), "Can Flow Beat the Date? Date, Dose and the Month-End
Treasury Rally", Zenodo. doi:10.5281/zenodo.25699637
The paper tests its calendar rule on government bonds only. Applying it to stock
index futures is our own extension, not a replication.

Rules (meta.json "rules"):
1. Trade ES=F, NQ=F, RTY=F and YM=F (front contracts), each with a long notional
   weight of 25% of NAV when the position is on (100% gross in total). The choice
   of stock index futures and equal weights is entirely ours: the paper tests its
   calendar rule only on government bonds (our choice).
2. Hold the position over the last three NYSE sessions of every calendar month,
   so that it earns the returns from the close of the fourth-to-last session to
   the close of the last session. The three-day window is the paper's bond rule;
   using it on stocks is ours. There is no other signal, filter, stop or
   volatility scaling.
3. Decide daily. Let k be the number of NYSE sessions in the decision date's
   month that fall strictly after the decision date. Because orders fill at the
   next session's close, set each of the four weights to 25% when k is 4, 3 or 2,
   and set all weights to 0 for any other k. This enters at the close of the
   fourth-to-last session and exits at the close of the last one, so the strategy
   is out of the market roughly 85% of the time.
4. Count k from the NYSE holiday calendar known in advance, not from future price
   rows: weekdays excluding New Year's Day (moved to Monday if on a Sunday, not
   observed if on a Saturday), Martin Luther King Day, Presidents' Day, Good
   Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day,
   Thanksgiving and Christmas, with the usual Friday or Monday observance for
   fixed-date holidays falling on a weekend (our choice).

Implementation notes
* k is computed from the rule-based calendar of rule 4, not from
  ctx.sessions_left_in_month. One-off unscheduled closures are ignored.
* The full target is returned on every decision date, so while the position is on
  the engine brings drifted weights back to 25%.
* A market with no price on the decision date gets weight 0; the others stay at
  25%.
* The signal needs no price history; lookback only supplies the latest price.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.25
ENTRY_K = (4, 3, 2)
JUNETEENTH_FROM = 2022

MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6


def easter_sunday(year: int) -> pd.Timestamp:
    """Easter Sunday by the anonymous Gregorian algorithm."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, j = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - j) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday (Monday = 0) of a month."""
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def observed(holiday: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if holiday.day_of_week == SATURDAY:
        return holiday - pd.Timedelta(days=1)
    if holiday.day_of_week == SUNDAY:
        return holiday + pd.Timedelta(days=1)
    return holiday


def nyse_holidays(year: int) -> set[pd.Timestamp]:
    """Scheduled NYSE holidays of one year, as listed in rule 4."""
    may_end = pd.Timestamp(year=year, month=5, day=31)
    holidays = {
        nth_weekday(year, 1, MONDAY, 3),                   # Martin Luther King Day
        nth_weekday(year, 2, MONDAY, 3),                   # Presidents' Day
        easter_sunday(year) - pd.Timedelta(days=2),        # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),  # Memorial Day
        observed(pd.Timestamp(year=year, month=7, day=4)),
        nth_weekday(year, 9, MONDAY, 1),                   # Labor Day
        nth_weekday(year, 11, THURSDAY, 4),                # Thanksgiving
        observed(pd.Timestamp(year=year, month=12, day=25)),
    }
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != SATURDAY:
        holidays.add(observed(new_year))
    if year >= JUNETEENTH_FROM:
        holidays.add(observed(pd.Timestamp(year=year, month=6, day=19)))
    return holidays


def sessions_after(date: pd.Timestamp) -> int:
    """NYSE sessions strictly after ``date`` in the same calendar month."""
    day = date.normalize()
    month_end = day + pd.offsets.MonthEnd(0)
    later = pd.date_range(day + pd.Timedelta(days=1), month_end, freq="D")
    holidays = nyse_holidays(day.year)
    return sum(1 for d in later if d.day_of_week < SATURDAY and d not in holidays)


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_window = sessions_after(ctx.date) in ENTRY_K
        close = prices.iloc[-1]
        return {
            t: (SLICE if in_window and t in close.index and pd.notna(close[t]) else 0.0)
            for t in self.universe
        }
