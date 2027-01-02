"""Front-running the Goldman roll with commodity calendar spreads.

Paper: Mou, Y. (2011), "Limits to Arbitrage and Commodity Index Investment".
doi:10.7916/d8h41zdd

Rules (meta.json "rules"):
1. Universe: 18 commodities, each traded through its front future (X=F) and next
   future (X2=F): cocoa CJ, coffee KT, corn ZC, cotton TT, soybeans ZS, sugar YO,
   Kansas wheat KE, Chicago wheat ZW, feeder cattle GF, lean hogs HE, live cattle
   LE, Brent BZ, WTI CL, gasoline RB, heating oil HO, natural gas NG, gold GC,
   silver SI.
2. A commodity takes part only in the months in which the S&P GSCI rolls it
   (month numbers): CJ, KT, ZC, KE, ZW and SI: 2, 4, 6, 8, 11. TT: 2, 4, 6, 11.
   ZS: 2, 4, 6, 10, 12. YO: 2, 4, 6, 9. GF: 2, 3, 4, 7, 8, 9, 10, 12.
   HE: 1, 3, 5, 6, 7, 9, 11. LE: 1, 3, 5, 7, 9, 11. GC: 1, 3, 5, 7, 11.
   BZ, CL, RB, HO and NG: every month.
3. Each position is a calendar spread: short the contract the index is about to
   leave and long the one it is about to enter, in equal notional. The front
   future (X=F) stands for the expiring contract and the next future (X2=F) for
   the later one.
4. Entry for roll month m: the index's first roll day is the 5th session of month
   m. The spreads are built in five equal fifths at the closes of the sessions 10,
   9, 8, 7 and 6 sessions before that day, which are the 6th-last through 2nd-last
   sessions of month m-1. Because orders fill at the next session's close, each
   target is decided one session before the close at which it applies. Sessions
   are NYSE sessions.
5. Exit: hold the full spreads through the last session of month m-1 and sessions
   1 to 4 of month m. Then remove one fifth at each of the closes of sessions 5,
   6, 7, 8 and 9 of month m, so nothing is left after the close of session 9.
6. Weights: let N be the number of commodities that roll in month m. At the close
   of a session where a fraction f of the spreads is on (f from 0.2 to 1), each of
   those N commodities has weight -f/N in X=F and +f/N in X2=F.
7. Outside these windows all weights are zero and the capital stays in cash.
   Between changes in the fraction f, the code returns no change.

Implementation notes
* The decision on session t sets the position for the close of the next session s.
  An order is sent only when (roll month, f) for s differs from that for t.
* Exception: if nothing is held while s calls for a position (the first decision
  of the backtest can fall inside a window), the target for s is sent anyway.
* The NYSE calendar is built here from the holiday rules and known special
  closures, so sessions left in a month never depend on the price index.
* A commodity with no price for either leg on the decision date is dropped, and N
  counts the remaining rolling commodities.
* Weights are multiplied by 0.9999 so that rounding cannot push gross exposure
  above the limit of 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EVERY_MONTH = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12)
GRAIN_MONTHS = (2, 4, 6, 8, 11)
ROLL_MONTHS = {
    "CJ": GRAIN_MONTHS,
    "KT": GRAIN_MONTHS,
    "ZC": GRAIN_MONTHS,
    "TT": (2, 4, 6, 11),
    "ZS": (2, 4, 6, 10, 12),
    "YO": (2, 4, 6, 9),
    "KE": GRAIN_MONTHS,
    "ZW": GRAIN_MONTHS,
    "GF": (2, 3, 4, 7, 8, 9, 10, 12),
    "HE": (1, 3, 5, 6, 7, 9, 11),
    "LE": (1, 3, 5, 7, 9, 11),
    "BZ": EVERY_MONTH,
    "CL": EVERY_MONTH,
    "RB": EVERY_MONTH,
    "HO": EVERY_MONTH,
    "NG": EVERY_MONTH,
    "GC": (1, 3, 5, 7, 11),
    "SI": GRAIN_MONTHS,
}

STEPS = 5               # the spreads are built and removed in fifths
FIRST_ROLL_SESSION = 5  # the index's first roll day within month m
GROSS_BUFFER = 0.9999

SPECIAL_CLOSURES = ("2012-10-29", "2012-10-30", "2018-12-05", "2025-01-09")


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday (Monday = 0) of a month."""
    first = pd.Timestamp(year=year, month=month, day=1)
    return first + pd.Timedelta(days=(weekday - first.day_of_week) % 7 + 7 * (n - 1))


def _easter(year: int) -> pd.Timestamp:
    """Easter Sunday (Gregorian computus)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    g = (b - (b + 8) // 25 + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month, day = divmod(h + el - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    """A Saturday holiday is taken on Friday, a Sunday holiday on Monday."""
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _holidays(year: int) -> list[pd.Timestamp]:
    """Scheduled NYSE holidays of one year."""
    may_end = pd.Timestamp(year=year, month=5, day=31)
    days = [
        _nth_weekday(year, 1, 0, 3),                             # Martin Luther King Day
        _nth_weekday(year, 2, 0, 3),                             # Presidents' Day
        _easter(year) - pd.Timedelta(days=2),                    # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),        # Memorial Day
        _observed(pd.Timestamp(year=year, month=7, day=4)),      # Independence Day
        _nth_weekday(year, 9, 0, 1),                             # Labor Day
        _nth_weekday(year, 11, 3, 4),                            # Thanksgiving
        _observed(pd.Timestamp(year=year, month=12, day=25)),    # Christmas
    ]
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != 5:  # a Saturday New Year is not observed
        days.append(_observed(new_year))
    if year >= 2022:
        days.append(_observed(pd.Timestamp(year=year, month=6, day=19)))  # Juneteenth
    return days


NYSE = np.busdaycalendar(holidays=np.array(
    [d.strftime("%Y-%m-%d") for y in range(2010, 2051) for d in _holidays(y)] + list(SPECIAL_CLOSURES),
    dtype="datetime64[D]",
))


def _roll_state(day: np.datetime64) -> tuple[int, int]:
    """(roll month, fifths on) at the close of session ``day``; (0, 0) outside the windows."""
    month = day.astype("datetime64[M]")
    month_number = int(month.astype(int)) % 12 + 1
    first_day = month.astype("datetime64[D]")
    next_first_day = (month + 1).astype("datetime64[D]")
    after = day + np.timedelta64(1, "D")
    ordinal = int(np.busday_count(first_day, after, busdaycal=NYSE))          # 1 = first session
    remaining = int(np.busday_count(after, next_first_day, busdaycal=NYSE))   # 0 = last session

    if remaining <= STEPS:  # entry window of next month's roll
        return month_number % 12 + 1, min(STEPS + 1 - remaining, STEPS)
    if ordinal < FIRST_ROLL_SESSION:  # fully on, before the index rolls
        return month_number, STEPS
    if ordinal < FIRST_ROLL_SESSION + STEPS - 1:  # one fifth off per roll day
        return month_number, FIRST_ROLL_SESSION + STEPS - 1 - ordinal
    return 0, 0


class Strategy(BaseStrategy):
    universe = [ticker for root in ROLL_MONTHS for ticker in (f"{root}=F", f"{root}2=F")]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today = np.datetime64(ctx.date.strftime("%Y-%m-%d"), "D")
        next_session = np.busday_offset(today + np.timedelta64(1, "D"), 0, roll="forward", busdaycal=NYSE)

        roll_month, fifths = _roll_state(next_session)
        unchanged = (roll_month, fifths) == _roll_state(today)
        missing_position = fifths > 0 and not ctx.holdings
        if unchanged and not missing_position:
            return None

        target = {ticker: 0.0 for ticker in self.universe}
        if fifths == 0:
            return target

        last = prices.iloc[-1]
        rolling = [
            root for root, months in ROLL_MONTHS.items()
            if roll_month in months
            and np.isfinite(last[f"{root}=F"])
            and np.isfinite(last[f"{root}2=F"])
        ]
        if not rolling:
            return target

        size = GROSS_BUFFER * (fifths / STEPS) / len(rolling)
        for root in rolling:
            target[f"{root}=F"] = -size
            target[f"{root}2=F"] = size
        return target
