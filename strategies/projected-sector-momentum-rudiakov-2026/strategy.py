"""Sector momentum traded once per twenty sessions (projected allocation).

Paper: Rudiakov, E. (2026), "One Rebalance, Twenty Signals", Zenodo working
paper. doi:10.5281/zenodo.25719511

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV and XLY. SPY is not traded.
2. Trading clock: count NYSE sessions with 3 January 2005 as session 0. A trade
   session is every session whose number is a multiple of 20 (the first schedule
   of the paper's twenty, our choice). On this clock 20 January 2016 is a trade
   session. The decision is made on the session just before each trade session
   (so 19 January 2016 and every 20th session after it) and executes at the trade
   session's close. On all other days return no change.
3. Basket for lag j (j = 0 to 19): take the close j sessions before the decision
   date, compute each ETF's total return over the 126 sessions ending there
   (adjusted close at that point divided by the adjusted close 126 sessions
   earlier, minus 1), and rank the nine ETFs. Ties are broken by ticker in
   alphabetical order. Lag 0 is the decision date itself.
4. Each basket a_j puts one third on each of the three highest-ranked ETFs and
   zero on the other six.
5. Target weights are 21/40 (52.5%) of basket a_0 plus, for j = 1 to 19,
   (20 - j)/400 of basket a_j. Weights of an ETF that appears in several baskets
   are added. The result is long-only and sums to 100%.
6. Trade to the target weights at the trade session's close, then let the
   holdings drift with no further trading until the next trade session. There are
   no stops, filters or volatility scaling.

Implementation notes
* The price window does not reach back to 2005, so sessions are counted on the
  NYSE calendar from the decision date 19 January 2016 (the session before a
  trade session). The holiday list is built from the exchange's rules, plus the
  one-off closures of 5 December 2018 and 9 January 2025.
* The engine fills at the close of the session after the decision, which is the
  trade session's close. No extra lag is added.
* Start-up reading: if nothing is held on a day that is not a decision date (the
  engine's forced first decision), buy the target of the most recent scheduled
  decision date, computed from data up to that date only, so the strategy is
  invested as if it had already been running.
* At least 146 sessions are needed (126 + 19 lags + 1); otherwise no change.
  lookback = 170 also covers the start-up case (up to 19 sessions further back).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
CYCLE = 20
MOMENTUM_SESSIONS = 126
TOP_N = 3
LAG_WEIGHTS = [21.0 / 40.0] + [(CYCLE - j) / 400.0 for j in range(1, CYCLE)]
MIN_ROWS = MOMENTUM_SESSIONS + CYCLE

# A decision date on the paper's clock (session before the 20 January 2016 trade).
ANCHOR_DECISION = np.datetime64("2016-01-19", "D")
FIRST_HOLIDAY_YEAR = 2016
LAST_HOLIDAY_YEAR = 2045
SPECIAL_CLOSURES = [pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09")]


def nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday (Monday = 0) of a month."""
    first = pd.Timestamp(year=year, month=month, day=1)
    shift = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=shift)


def easter_sunday(year: int) -> pd.Timestamp:
    """Gregorian Easter (anonymous algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month, day = divmod(h + el - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def observed(day: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def nyse_holidays(year: int) -> list[pd.Timestamp]:
    """Regular NYSE full-day holidays of one year."""
    days = [
        nth_weekday(year, 1, 0, 3),
        nth_weekday(year, 2, 0, 3),
        easter_sunday(year) - pd.Timedelta(days=2),
        nth_weekday(year, 6, 0, 1) if False else nth_weekday(year, 9, 0, 1),
        nth_weekday(year, 11, 3, 4),
        # Last Monday of May: one week before the first Monday of June.
        nth_weekday(year, 6, 0, 1) - pd.Timedelta(days=7),
        observed(pd.Timestamp(year=year, month=7, day=4)),
        observed(pd.Timestamp(year=year, month=12, day=25)),
    ]
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != 5:  # a Saturday New Year's Day is not observed
        days.append(observed(new_year))
    if year >= 2022:
        days.append(observed(pd.Timestamp(year=year, month=6, day=19)))
    return days


HOLIDAYS = np.array(
    [
        day.to_datetime64()
        for year in range(FIRST_HOLIDAY_YEAR, LAST_HOLIDAY_YEAR + 1)
        for day in nyse_holidays(year)
    ]
    + [day.to_datetime64() for day in SPECIAL_CLOSURES],
    dtype="datetime64[D]",
)


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "D"
    lookback = 170

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        day = ctx.date.to_datetime64().astype("datetime64[D]")
        # Sessions since the latest scheduled decision date (0 = today is one).
        since_decision = int(np.busday_count(ANCHOR_DECISION, day, holidays=HOLIDAYS)) % CYCLE
        if since_decision != 0 and ctx.holdings:
            return None

        # Data up to the scheduled decision date only.
        history = prices[TICKERS].iloc[: len(prices) - since_decision]
        if len(history) < MIN_ROWS:
            return None
        history = history.iloc[-MIN_ROWS:]
        if history.isna().any().any():
            return None

        target = {t: 0.0 for t in TICKERS}
        for lag, lag_weight in enumerate(LAG_WEIGHTS):
            end = len(history) - 1 - lag
            momentum = history.iloc[end] / history.iloc[end - MOMENTUM_SESSIONS] - 1.0
            ranked = sorted(TICKERS, key=lambda t: (-float(momentum[t]), t))
            for ticker in ranked[:TOP_N]:
                target[ticker] += lag_weight / TOP_N
        return target
