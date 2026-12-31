"""Ramadan effect in the Kuwaiti stock market.

Paper: Sonjaya, A. R. and Wahyudi, I. (2016), "The Ramadan effect: Illusion or
reality?", Arab Economic and Business Journal 11(1), 55-71.
doi:10.1016/j.aebj.2016.03.001

Rules (meta.json "rules"):
1. Trade only KWT, at 100% of NAV when invested (our choice of size). The
   authors single out Kuwait, Oman and Tunisia as the markets where the effect
   can be exploited; Oman and Tunisia have no usable ETF. The paper's other
   seven markets are not traded.
2. Ramadan runs from 1 Ramadan up to the day before Eid al-Fitr (1 Shawwal),
   using a fixed table of Saudi Umm al-Qura Gregorian dates (our choice),
   written as (1 Ramadan, Eid al-Fitr): see RAMADAN below.
3. Buy at the beginning of Ramadan: the purchase is filled at the close of the
   last NYSE session before 1 Ramadan, so the first return earned is that of
   the first session in Ramadan. Because orders fill one session after the
   decision, on each date t look at the second NYSE session after t. If that
   session falls within Ramadan and KWT is not held, set its weight to 100%.
4. Sell at the end of Ramadan: the sale is filled at the close of the last NYSE
   session before Eid al-Fitr (our choice; the paper also allows shortly after
   Eid). On date t, if the second NYSE session after t does not fall within
   Ramadan and KWT is held, set its weight to 0.
5. On all other dates make no change. Outside Ramadan the portfolio is entirely
   in cash, so it is out of the market about 11 months of each year.

Implementation notes
* A session date s is in Ramadan if 1 Ramadan <= s < Eid al-Fitr.
* The second NYSE session after t comes from the published holiday calendar
  (computed below), not from future data. One-off closures are ignored.
* KWT is "held" if it appears in ctx.holdings.
* A first decision date inside a Ramadan window buys then, provided the second
  session after it is still in Ramadan.
* No purchase is made if KWT has no price on the decision date.
* lookback = 5 sessions: only the latest price is used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "KWT"
INVESTED_WEIGHT = 1.0
SESSIONS_AHEAD = 2

# (1 Ramadan, Eid al-Fitr), Saudi Umm al-Qura calendar.
RAMADAN = tuple(
    (pd.Timestamp(start), pd.Timestamp(eid))
    for start, eid in (
        ("2015-06-18", "2015-07-17"),
        ("2016-06-06", "2016-07-06"),
        ("2017-05-27", "2017-06-25"),
        ("2018-05-17", "2018-06-15"),
        ("2019-05-06", "2019-06-04"),
        ("2020-04-24", "2020-05-24"),
        ("2021-04-13", "2021-05-13"),
        ("2022-04-02", "2022-05-02"),
        ("2023-03-23", "2023-04-21"),
        ("2024-03-11", "2024-04-10"),
        ("2025-03-01", "2025-03-30"),
        ("2026-02-18", "2026-03-20"),
        ("2027-02-08", "2027-03-09"),
        ("2028-01-28", "2028-02-26"),
        ("2029-01-16", "2029-02-14"),
        ("2030-01-05", "2030-02-04"),
        ("2030-12-26", "2031-01-24"),
        ("2031-12-15", "2032-01-14"),
    )
)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday (Monday = 0) of a month."""
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _easter(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday (arithmetic computus)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    weekday_term = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * weekday_term) // 451
    month, day = divmod(h + weekday_term - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    """Regular NYSE full-day holidays of a year."""
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == 6:
        new_year = new_year + pd.Timedelta(days=1)
    may_end = pd.Timestamp(year=year, month=5, day=31)
    holidays = {
        new_year,
        _nth_weekday(year, 1, 0, 3),                          # Martin Luther King Day
        _nth_weekday(year, 2, 0, 3),                          # Presidents' Day
        _easter(year) - pd.Timedelta(days=2),                 # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),     # Memorial Day
        _observed(pd.Timestamp(year=year, month=7, day=4)),   # Independence Day
        _nth_weekday(year, 9, 0, 1),                          # Labor Day
        _nth_weekday(year, 11, 3, 4),                         # Thanksgiving
        _observed(pd.Timestamp(year=year, month=12, day=25)), # Christmas
    }
    if year >= 2022:
        holidays.add(_observed(pd.Timestamp(year=year, month=6, day=19)))  # Juneteenth
    return holidays


def _session_after(day: pd.Timestamp, count: int) -> pd.Timestamp:
    """The count-th NYSE session after ``day``."""
    current = day.normalize()
    found = 0
    while found < count:
        current = current + pd.Timedelta(days=1)
        if current.day_of_week < 5 and current not in _nyse_holidays(current.year):
            found += 1
    return current


def _in_ramadan(day: pd.Timestamp) -> bool:
    return any(start <= day < eid for start, eid in RAMADAN)


class Strategy(BaseStrategy):
    universe = ["KWT"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target_in_ramadan = _in_ramadan(_session_after(ctx.date, SESSIONS_AHEAD))
        held = TICKER in ctx.holdings

        if target_in_ramadan and not held:
            if pd.isna(prices[TICKER].iloc[-1]):
                return None
            return {TICKER: INVESTED_WEIGHT}
        if held and not target_in_ramadan:
            return {TICKER: 0.0}
        return None
