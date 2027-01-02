"""Same-weekday stock return seasonality (long-short).

Paper: Keloharju, M., Linnainmaa, J. T. and Nyberg, P. M. (2016), "Return
Seasonalities", The Journal of Finance 71(4), 1557-1590. doi:10.1111/jofi.12398

Rules (meta.json "rules"):
1. Rebalance every NYSE session. At the close of decision day d, the target day t
   is the second NYSE session after d: orders fill at the close of d+1, so the
   new positions earn the return from that close to the close of t. Let w be the
   weekday (Monday to Friday) of t, taken from the scheduled NYSE holiday
   calendar.
2. For each stock that is an S&P 500 member on day d, compute daily
   close-to-close returns from adjusted closes on all sessions up to and
   including d, going back at most 20 years. Our prices start in 2016, so in
   practice this is all the history available.
3. On each past session, subtract from every stock's return the equal-weighted
   average return of all the stocks in that day's set of current members that
   have a return on that session (the cross-section used is our choice).
4. A stock's signal is the simple average of its demeaned returns over the past
   sessions that fell on weekday w.
5. Only stocks with at least five years of return history (at least 1260 daily
   returns up to d; the session count is our choice) and a positive market value
   on d are ranked.
6. Rank the eligible stocks on the signal and cut them into ten equal-sized
   groups (deciles, as in the paper's monthly stock strategy). Buy the top decile
   and short the bottom decile.
7. Weight stocks within each decile by market value (shares outstanding times
   price) known on d. The long side totals +100% of NAV and the short side -100%.
8. Hold for one session and form the portfolio again at every session, with no
   filter, stop or volatility scaling. If fewer than 100 stocks are eligible,
   hold no positions (our choice).

Implementation notes
* "That day's set of current members" (rule 3) is read as the members on the
  decision date d (the columns of ``prices``), applied to every past session.
* The NYSE holidays are built by rule; unscheduled closures are ignored.
* Returns are never forward-filled: a missing price leaves the returns on both
  sides of it missing. A stock also needs a price on d to be ranked.
* Each decile holds floor(eligible / 10) stocks. Ties in the signal are broken
  by ticker.
* Market value is ``ctx.accounts.market_cap``, which is the whole company for
  each of its share classes.
* Each leg is scaled by a factor a hair below 1, so that rounding cannot push
  gross exposure above 2.
* ``expanding = True`` gives all history so far; lookback = 1261 closes gives the
  1260 returns the first stocks need.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SESSIONS_AHEAD = 2
MIN_RETURNS = 1260
MAX_RETURNS = 20 * 252
MIN_ELIGIBLE = 100
GROUPS = 10
LEG = 1.0 - 1e-12
JUNETEENTH_FROM = 2022


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday (Monday = 0) of a month."""
    first = pd.Timestamp(year, month, 1)
    return first + pd.Timedelta(days=(weekday - first.day_of_week) % 7 + 7 * (n - 1))


def _easter(year: int) -> pd.Timestamp:
    """Easter Sunday in the Gregorian calendar."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    g = (b - (b + 8) // 25 + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    offset = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * offset) // 451
    month, day = divmod(h + offset - 7 * m + 114, 31)
    return pd.Timestamp(year, month, day + 1)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    """A Saturday holiday moves to Friday, a Sunday holiday to Monday."""
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _holidays(year: int) -> set[pd.Timestamp]:
    """Scheduled NYSE holidays of a year."""
    memorial_end = pd.Timestamp(year, 5, 31)
    days = {
        _nth_weekday(year, 1, 0, 3),                                  # Martin Luther King Jr. Day
        _nth_weekday(year, 2, 0, 3),                                  # Washington's Birthday
        _easter(year) - pd.Timedelta(days=2),                         # Good Friday
        memorial_end - pd.Timedelta(days=memorial_end.day_of_week),   # Memorial Day
        _observed(pd.Timestamp(year, 7, 4)),                          # Independence Day
        _nth_weekday(year, 9, 0, 1),                                  # Labor Day
        _nth_weekday(year, 11, 3, 4),                                 # Thanksgiving
        _observed(pd.Timestamp(year, 12, 25)),                        # Christmas
    }
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week != 5:  # a Saturday New Year's Day is not observed
        days.add(_observed(new_year))
    if year >= JUNETEENTH_FROM:
        days.add(_observed(pd.Timestamp(year, 6, 19)))
    return days


def _target_weekday(date: pd.Timestamp) -> int:
    """Weekday of the second scheduled NYSE session after ``date``."""
    day = date.normalize()
    found = 0
    while found < SESSIONS_AHEAD:
        day += pd.Timedelta(days=1)
        if day.day_of_week < 5 and day not in _holidays(day.year):
            found += 1
    return day.day_of_week


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "D"
    lookback = MIN_RETURNS + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(MAX_RETURNS + 1):]
        closes = window.to_numpy(dtype=float)
        closes = np.where(closes > 0.0, closes, np.nan)
        returns = closes[1:] / closes[:-1] - 1.0
        have_return = np.isfinite(returns)

        market_cap = ctx.accounts.market_cap.reindex(prices.columns).to_numpy(dtype=float)
        eligible = (
            (have_return.sum(axis=0) >= MIN_RETURNS)
            & np.isfinite(closes[-1])
            & np.isfinite(market_cap)
            & (market_cap > 0.0)
        )

        # Demeaned returns on the past sessions that fell on the target weekday.
        same_day = np.asarray(window.index[1:].day_of_week == _target_weekday(ctx.date))
        day_returns = returns[same_day]
        valid = have_return[same_day]
        row_mean = np.where(valid, day_returns, 0.0).sum(axis=1) / np.maximum(valid.sum(axis=1), 1)
        demeaned = np.where(valid, day_returns - row_mean[:, None], 0.0)
        count = valid.sum(axis=0)
        signal = np.where(count > 0, demeaned.sum(axis=0) / np.maximum(count, 1), np.nan)

        table = pd.DataFrame(
            {"signal": signal, "cap": market_cap}, index=prices.columns
        ).loc[eligible & np.isfinite(signal)]
        if len(table) < MIN_ELIGIBLE:
            return {}

        # Sort by ticker first, then stably by signal, so ties are deterministic.
        ranked = table.sort_index().sort_values("signal", kind="stable")
        size = len(ranked) // GROUPS
        shorts = ranked["cap"].iloc[:size]
        longs = ranked["cap"].iloc[-size:]

        targets = {ticker: float(w) for ticker, w in (LEG * longs / longs.sum()).items()}
        targets.update({ticker: float(-w) for ticker, w in (LEG * shorts / shorts.sum()).items()})
        return targets
