"""Projected-allocation momentum applied to futures (our extension).

Paper: Rudiakov, E. (2026), "One Rebalance, Twenty Signals", Zenodo.
doi:10.5281/zenodo.25719511. The paper studies US sector ETFs and has no futures
test: applying its allocation rule to these twelve futures is our own extension.

Rules (meta.json "rules"):
1. Universe (our choice): ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F,
   ZS=F, 6E=F and 6J=F, on back-adjusted front-contract prices.
2. For every session s, rank the twelve markets by their total return over the
   126 daily returns ending at the previous session (close of s-1 divided by
   close of s-127, minus 1). The basket a(s) puts one third on each of the three
   highest-ranked markets and zero on the others. Ties are broken by ticker in
   alphabetical order. No volatility scaling, absolute-return filter or short
   side.
3. A basket is formed on every session, whether or not trading is allowed, and
   the latest twenty are used: a(t), a(t-1), ..., a(t-19), where t is the session
   on which the trade executes.
4. Trades execute only at the close of every twentieth NYSE session, counting
   3 January 2005 as session 0 (execution sessions are those whose count is
   divisible by 20). The decision is made at the close of the session before, so
   a(t) uses closes up to t-1.
5. Target weights use H = 20: a(t) gets (H+1)/(2H) = 0.525, and each older basket
   a(t-j), j = 1 to 19, gets (H-j)/H^2 = (20-j)/400. Each market's weight is the
   sum of these coefficients times its weight in each basket. The weights are
   non-negative and sum to 1 (100% of NAV in notional long futures).
6. On all other sessions return no change and let the positions drift until the
   next execution session.

Implementation notes
* On decision date d (the last row), the next session t is an execution session
  when (n(d) + 1) is divisible by 20, where n(d) counts NYSE sessions since
  3 January 2005. n(d) is computed from the calendar, not from the price window.
* The NYSE calendar is rebuilt from the holiday rules and the known special
  closures. Unscheduled closures announced later are not included.
* For basket a(t-j) the return is P[-1-j] / P[-127-j] - 1, so twenty baskets
  need 146 rows. With fewer rows nothing is held.
* Isolated missing closes are forward-filled (our choice). If fewer than three
  markets have a return for some basket, nothing is held.
* Before the first execution session of the backtest the portfolio is in cash.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_DAYS = 126
TOP_N = 3
H = 20
COEFFICIENTS = [(H + 1) / (2 * H)] + [(H - j) / H ** 2 for j in range(1, H)]
MIN_ROWS = MOMENTUM_DAYS + H

FIRST_SESSION = "2005-01-03"
FIRST_YEAR = 2005
JUNETEENTH_FROM = 2022
SPECIAL_CLOSURES = ["2007-01-02", "2012-10-29", "2012-10-30", "2018-12-05", "2025-01-09"]


def _day(year: int, month: int, day: int) -> pd.Timestamp:
    return pd.Timestamp(year=year, month=month, day=day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday (Monday = 0) of a month."""
    first = _day(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _nearest_weekday(date: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if date.day_of_week == 5:
        return date - pd.Timedelta(days=1)
    if date.day_of_week == 6:
        return date + pd.Timedelta(days=1)
    return date


def _easter(year: int) -> pd.Timestamp:
    """Easter Sunday in the Gregorian calendar."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    lag = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * lag) // 451
    month, day = divmod(h + lag - 7 * m + 114, 31)
    return _day(year, month, day + 1)


def _nyse_holidays(last_year: int) -> np.ndarray:
    """NYSE full-day closures from FIRST_YEAR to last_year."""
    days = [pd.Timestamp(text) for text in SPECIAL_CLOSURES]
    for year in range(FIRST_YEAR, last_year + 1):
        new_year = _day(year, 1, 1)
        if new_year.day_of_week != 5:  # a Saturday New Year's Day is not observed
            days.append(_nearest_weekday(new_year))
        may_end = _day(year, 5, 31)
        days.extend([
            _nth_weekday(year, 1, 0, 3),                     # Martin Luther King Jr. Day
            _nth_weekday(year, 2, 0, 3),                     # Presidents' Day
            _easter(year) - pd.Timedelta(days=2),            # Good Friday
            may_end - pd.Timedelta(days=may_end.day_of_week),  # Memorial Day
            _nearest_weekday(_day(year, 7, 4)),              # Independence Day
            _nth_weekday(year, 9, 0, 1),                     # Labor Day
            _nth_weekday(year, 11, 3, 4),                    # Thanksgiving
            _nearest_weekday(_day(year, 12, 25)),            # Christmas
        ])
        if year >= JUNETEENTH_FROM:
            days.append(_nearest_weekday(_day(year, 6, 19)))
    return np.array([d.to_datetime64() for d in days], dtype="datetime64[D]")


def _session_number(date: pd.Timestamp) -> int:
    """NYSE sessions from 3 January 2005 (session 0) to the session ``date``."""
    return int(np.busday_count(
        np.datetime64(FIRST_SESSION, "D"),
        date.to_datetime64().astype("datetime64[D]"),
        holidays=_nyse_holidays(date.year),
    ))


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F",
                "GC=F", "HG=F", "ZC=F", "ZS=F", "6E=F", "6J=F"]
    rebalance = "D"
    lookback = 160

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        # Trade only if the next session is an execution session.
        if (_session_number(ctx.date) + 1) % H != 0:
            return None
        if len(prices) < MIN_ROWS:
            return {}

        closes = prices[self.universe].ffill()
        target = {t: 0.0 for t in self.universe}
        for j, coefficient in enumerate(COEFFICIENTS):
            returns = closes.iloc[-1 - j] / closes.iloc[-1 - MOMENTUM_DAYS - j] - 1.0
            valid = [t for t in self.universe if math.isfinite(returns[t])]
            if len(valid) < TOP_N:
                return {}
            ranked = sorted(valid, key=lambda t: (-returns[t], t))
            for ticker in ranked[:TOP_N]:
                target[ticker] += coefficient / TOP_N
        return target
