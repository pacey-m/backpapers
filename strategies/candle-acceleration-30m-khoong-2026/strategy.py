"""Candle acceleration: volume-weighted candle impulse on 15-minute bars.

Paper: Khoong, W. H. (2026), "Novel Physics-Inspired Trading Signals from OHLCV
Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume
Propulsion", arXiv:2612.08094.

Rules (meta.json "rules"):
1. Trade AAPL, AMZN, META, NFLX, NVDA and TSLA, each independently and long or
   flat only. Each stock has a fixed slice of one sixth of NAV. A long stock has
   target weight w/6, where w is the position fraction in force when the position
   was opened, and a flat stock has 0. No short positions and no leverage.
2. Use 15-minute regular-session bars with open, close and volume. Decide at the
   end of every bar (09:45 to 15:45, and at the close), and fill at the next
   bar's start. Bars are one continuous sequence across days.
3. Q = volume * (close - open). The acceleration is a(t) = Q(t-1) / |Q(t-2)|.
   If Q(t-2) is zero or any input is missing, a(t) is undefined.
4. Enter or keep a long position when a(t) >= K, a(t) > 0, and close(t) is
   strictly above close(t-1).
5. If a(t) is defined and any of those conditions fails, exit (or stay flat).
   If a(t) is undefined, leave the state unchanged. No maximum holding time.
6. Stop-loss: if a completed bar closes at or below entry price * (1 - L), exit
   at the next fill. L is the value selected when the position was opened. The
   stop takes priority over the signal on that bar. A later bar may re-enter.
7. Choose K, w and L separately for each stock at the first decision and again
   every 25 sessions, using only completed bars before the retune session (the
   whole history available, up to the engine's limit of about 700 sessions).
8. Try every combination of K, w and L, simulate each on the training bars with
   fills at the next bar's open and no costs, and pick the highest compounded
   return of that stock. Ties go to the baseline (K=1, w=1.0, L=0.10) if it is
   among them, otherwise to the first in the listed order.

Implementation notes
* The stop is close-based: it is checked on completed 15-minute bar closes only.
* No state is kept between calls. The retune schedule counts NYSE sessions from
  the first decision (2017-12-28), and the parameters are recomputed from the
  price window whenever they are needed.
* Intraday data starts on 2016-01-04, so the engine can supply at most about
  500 sessions (13,000 bars) at the first decision, not 700. The training window
  is the 474 sessions before the retune session. This keeps it inside the price
  window for the whole 25-session period, and for a position carried over from
  the previous period into the first session of the next one. (A position held
  longer than that would have its L chosen on the part of its training window
  still in the price window.)
* The parameters of an open position come from the retune period of the bar on
  which its entry was decided (the last bar before the entry time).
* A position that stays long is returned as None (kept as opened, at its own
  w/6), so it is not re-traded when another stock changes.
* A missing close at t or t-1 also makes a(t) undefined. Training skips bars
  with missing values.
* In training, an open trade, or a fill with no following bar, is marked at the
  last close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["AAPL", "AMZN", "META", "NFLX", "NVDA", "TSLA"]
SLICE = 1.0 / 6.0

K_GRID = [0.0, 0.1, 0.25, 0.4, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0]
W_GRID = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
L_GRID = [0.05, 0.10, 0.15, 0.20, 0.25]
BASELINE = (6, 5, 1)  # grid positions of K = 1, w = 1.0, L = 0.10
TIE_TOLERANCE = 1e-10

RETUNE_SESSIONS = 25
TRAIN_SESSIONS = 474
BARS_PER_SESSION = 26
FIRST_DECISION = np.datetime64("2017-12-28")

DECISION_TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in range(585, 960, 15)] + ["close"]


def _easter(year: int) -> np.datetime64:
    """Easter Sunday (Gregorian computus)."""
    golden = year % 19
    century, rest = divmod(year, 100)
    correction = (century - (century + 8) // 25 + 1) // 3
    epact = (19 * golden + century - century // 4 - correction + 15) % 30
    offset = (32 + 2 * (century % 4) + 2 * (rest // 4) - epact - rest % 4) % 7
    shift = (golden + 11 * epact + 22 * offset) // 451
    month, day = divmod(epact + offset - 7 * shift + 114, 31)
    return np.datetime64(f"{year}-{month:02d}-{day + 1:02d}")


def _observed(year: int, month: int, day: int) -> np.datetime64:
    """A fixed-date holiday: Saturday moves to Friday, Sunday to Monday."""
    date = np.datetime64(f"{year}-{month:02d}-{day:02d}")
    weekday = pd.Timestamp(date).day_of_week
    if weekday == 5:
        return date - np.timedelta64(1, "D")
    if weekday == 6:
        return date + np.timedelta64(1, "D")
    return date


def _nth_weekday(year: int, month: int, n: int, weekmask: str) -> np.datetime64:
    start = np.datetime64(f"{year}-{month:02d}-01")
    return np.busday_offset(start, n, roll="forward", weekmask=weekmask)


def _nyse_holidays(first_year: int, last_year: int) -> list[np.datetime64]:
    days = [np.datetime64("2018-12-05"), np.datetime64("2025-01-09")]  # special closures
    for year in range(first_year, last_year + 1):
        new_year = np.datetime64(f"{year}-01-01")
        if pd.Timestamp(new_year).day_of_week != 5:  # not moved back when on a Saturday
            days.append(_observed(year, 1, 1))
        days.append(_nth_weekday(year, 1, 2, "Mon"))
        days.append(_nth_weekday(year, 2, 2, "Mon"))
        days.append(_easter(year) - np.timedelta64(2, "D"))
        days.append(_nth_weekday(year, 6, -1, "Mon"))  # last Monday of May
        if year >= 2022:
            days.append(_observed(year, 6, 19))
        days.append(_observed(year, 7, 4))
        days.append(_nth_weekday(year, 9, 0, "Mon"))
        days.append(_nth_weekday(year, 11, 3, "Thu"))
        days.append(_observed(year, 12, 25))
    return days


CALENDAR = np.busdaycalendar(holidays=_nyse_holidays(2014, 2050))


def _period(when: pd.Timestamp) -> int:
    """Number of the retune period that the session of ``when`` belongs to."""
    day = np.datetime64(when.date(), "D")
    sessions = int(np.busday_count(FIRST_DECISION, day, busdaycal=CALENDAR))
    return max(sessions, 0) // RETUNE_SESSIONS


def _stopped_returns(
    start: int, end: int, stop: float, close: np.ndarray, fill: np.ndarray, entries: np.ndarray
) -> list[float]:
    """Trade returns within one signal run (entry bar to exit bar) under a stop-loss."""
    returns: list[float] = []
    while True:
        price = fill[start]
        hits = np.flatnonzero(close[start + 1 : end + 1] <= price * (1.0 - stop))
        if hits.size == 0:
            returns.append(fill[end] / price - 1.0)
            return returns
        stop_bar = start + 1 + hits[0]
        returns.append(fill[stop_bar] / price - 1.0)
        following = np.searchsorted(entries, stop_bar, side="right")
        if following >= entries.size or entries[following] >= end:
            return returns
        start = entries[following]


def _select(open_: np.ndarray, close: np.ndarray, volume: np.ndarray) -> tuple[float, float, float]:
    """The (K, w, L) with the highest compounded return on the training bars."""
    valid = np.isfinite(open_) & np.isfinite(close) & np.isfinite(volume)
    open_, close, volume = open_[valid], close[valid], volume[valid]
    n = close.size
    baseline = (K_GRID[BASELINE[0]], W_GRID[BASELINE[1]], L_GRID[BASELINE[2]])
    if n < 3:
        return baseline

    q = volume * (close - open_)
    bars = np.flatnonzero(q[:-2] != 0.0) + 2  # bars on which a(t) is defined
    accel = q[bars - 1] / np.abs(q[bars - 2])
    candidate = (accel > 0.0) & (close[bars] > close[bars - 1])
    fill = np.append(open_[1:], close[-1])  # price of an order decided on each bar

    weights = np.array(W_GRID)
    scores = np.zeros((len(K_GRID), len(W_GRID), len(L_GRID)))  # log growth
    for i, threshold in enumerate(K_GRID):
        on = candidate & (accel >= threshold)
        if not on.any():
            continue
        before = np.concatenate(([False], on[:-1]))
        starts = bars[on & ~before]
        ends = bars[~on & before]
        if ends.size < starts.size:
            ends = np.append(ends, n - 1)
        entries = bars[on]

        pairs = np.column_stack((np.minimum(starts + 1, n - 1), ends)).ravel()
        worst = np.minimum.reduceat(close, pairs)[::2] / fill[starts]
        plain = fill[ends] / fill[starts] - 1.0
        plain_score = np.log1p(np.outer(weights, plain)).sum(axis=1)

        for j, stop in enumerate(L_GRID):
            hit = worst <= 1.0 - stop
            if not hit.any():
                scores[i, :, j] = plain_score
                continue
            stopped: list[float] = []
            for start, end in zip(starts[hit], ends[hit]):
                stopped.extend(_stopped_returns(start, end, stop, close, fill, entries))
            returns = np.concatenate((plain[~hit], np.array(stopped)))
            scores[i, :, j] = np.log1p(np.outer(weights, returns)).sum(axis=1)

    best = scores.max()
    if scores[BASELINE] >= best - TIE_TOLERANCE:
        return baseline
    first = np.argmax(scores >= best - TIE_TOLERANCE)
    k, w, s = np.unravel_index(first, scores.shape)
    return K_GRID[k], W_GRID[w], L_GRID[s]


def _params(
    index: pd.DatetimeIndex,
    open_: np.ndarray,
    close: np.ndarray,
    volume: np.ndarray,
    period: int,
) -> tuple[float, float, float]:
    """Parameters of a retune period, from the bars before its first session."""
    retune_day = np.busday_offset(
        FIRST_DECISION, period * RETUNE_SESSIONS, roll="forward", busdaycal=CALENDAR
    )
    start_day = np.busday_offset(retune_day, -TRAIN_SESSIONS, busdaycal=CALENDAR)
    lo = index.searchsorted(pd.Timestamp(start_day).tz_localize(index.tz))
    hi = index.searchsorted(pd.Timestamp(retune_day).tz_localize(index.tz))
    return _select(open_[lo:hi], close[lo:hi], volume[lo:hi])


class Strategy(BaseStrategy):
    universe = ["AAPL", "AMZN", "META", "NFLX", "NVDA", "TSLA"]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "15Min"
    fields = ["open", "close", "volume"]
    # training window, one retune period and one session: 13,000 bars
    lookback = (TRAIN_SESSIONS + RETUNE_SESSIONS + 1) * BARS_PER_SESSION

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        if len(prices) < 3:
            return None
        index = prices.index
        opens, closes, volumes = prices["open"], prices["close"], prices["volume"]
        current = _period(ctx.date)
        changes: dict[str, float] = {}

        for ticker in TICKERS:
            open_ = opens[ticker].to_numpy(dtype=float)
            close = closes[ticker].to_numpy(dtype=float)
            volume = volumes[ticker].to_numpy(dtype=float)

            # a(t) from the two bars before t, and whether bar t closed higher
            q_prev = volume[-2] * (close[-2] - open_[-2])
            q_prev2 = volume[-3] * (close[-3] - open_[-3])
            defined = bool(
                np.isfinite([q_prev, q_prev2, close[-1], close[-2]]).all() and q_prev2 != 0.0
            )
            accel = float(q_prev / abs(q_prev2)) if defined else 0.0
            candidate = defined and accel > 0.0 and bool(close[-1] > close[-2])

            if ctx.holdings.get(ticker, 0.0) > 0.0:
                entry_price = ctx.entry_price[ticker]
                # Stop-loss first. L is only needed once the smallest stop is reached.
                if close[-1] <= entry_price * (1.0 - L_GRID[0]):
                    position = index.searchsorted(ctx.entry_date[ticker], side="left") - 1
                    opened = _period(index[max(position, 0)])
                    stop = _params(index, open_, close, volume, opened)[2]
                    if close[-1] <= entry_price * (1.0 - stop):
                        changes[ticker] = 0.0
                        continue
                if not defined:
                    continue
                if not candidate or accel < _params(index, open_, close, volume, current)[0]:
                    changes[ticker] = 0.0
            elif candidate:
                threshold, fraction, _ = _params(index, open_, close, volume, current)
                if accel >= threshold:
                    changes[ticker] = fraction * SLICE

        if not changes:
            return None
        target: dict[str, float | None] = {}
        for ticker in TICKERS:
            if ticker in changes:
                target[ticker] = changes[ticker]
            elif ctx.holdings.get(ticker, 0.0) > 0.0:
                target[ticker] = None
            else:
                target[ticker] = 0.0
        return target
