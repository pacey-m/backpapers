"""RSI(2) pullback in an uptrend on the Nasdaq-100 (QQQ).

Paper: Nozaki, A. (2026), "Time-Sharing Intraday Momentum and Overnight
Anomalies on the Nasdaq-100: An Evaluation on Pre-2019 Data", Zenodo.
doi:10.5281/zenodo.25528851

Rules (meta.json "rules"):
1. Trade QQQ only, long or flat. The portfolio weight is the exposure defined
   below (up to 2.0 of NAV); when there is no position, everything is in cash.
2. Decide twice each session: at 09:31 US Eastern, only for the opening gap exit,
   and one minute before the close (close-1), for entries, exits and the size
   reduction. At close-1 the current price stands for today's close.
3. Compute a 2-period RSI from daily close-to-close price changes, including
   today's. Smooth the gains and the absolute losses separately, each as
   new average = 0.5 x latest value + 0.5 x previous average, seeded with the
   first observation. RSI = 100 x smoothed gain / (smoothed gain + smoothed
   loss), or 50 if both are zero.
4. Compute the 200-session and 3-session simple moving averages of the close,
   both including today's close. Do not trade until 200 closes are available.
5. Entry (at close-1): if there is no position, RSI(2) is strictly below 10 and
   today's close is strictly above its 200-session average, buy at the close. Do
   not enter on a day on which the opening gap exit was triggered.
6. Exit (at close-1): keep an open position while today's close is at or below
   its 3-session average. Sell all of it at the close on the first day the close
   is strictly above that average. The 200-session filter and the RSI level play
   no part in the exit.
7. Size at entry: let a and b be the sample standard deviations of the last 14
   and last 60 daily close-to-close returns up to and including the entry day.
   Set h = 2 if b > 0 and a / b >= 1.15, otherwise h = 1 (also when b is
   unavailable or zero). The weight is min(2, 0.02 / (h x a)), or 1 if a is
   invalid or not positive.
8. One-time reduction: only at the close of the first session after the entry
   day, if the exit rule is not closing the position and the price is strictly
   below 99% of the entry day's close, sell half. The position stays halved until
   it is closed.
9. Opening gap exit (at 09:31): let u be the mean of |close / open - 1| over the
   14 sessions before today, C the previous close and O today's open. If a
   position is open and O <= C x (1 - u), sell all of it. Skip this check if
   today is a pre-holiday session, meaning there is a gap of at least two
   calendar days to the next trading date, other than an ordinary
   Friday-to-Monday weekend.
10. The size set at entry is not recalculated while the position is held, apart
    from the one-time halving. There is no other stop, target or time limit.

Implementation notes
* 1-minute bars are needed for the 09:30 open and the close-1 price, so
  lookback is counted in minutes (260 full sessions).
* A session's open is its first bar's open and its close is its last bar's close.
* The position is read from ctx.holdings. ctx.entry_price is the fill at the
  entry day's close. "Sell half" halves the weight currently held.
* Once a gap exit has sold the position, ctx no longer shows it. To apply the
  "no entry on a gap-exit day" part of rule 5, the rules are replayed over the
  past sessions in the window (starting flat) to see whether a position was open
  at the previous close. Past decisions use each session's close-1 price.
* The backtest starts flat: no position is taken over from before the start.
* The next trading date (rule 9) comes from the NYSE holiday rules, plus the
  one-off closures of 2018-12-05 and 2025-01-09, announced in advance.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
RSI_ALPHA = 0.5
RSI_ENTRY = 10.0
TREND_SESSIONS = 200
EXIT_SESSIONS = 3
SHORT_VOL = 14
LONG_VOL = 60
VOL_RATIO = 1.15
RISK_TARGET = 0.02
MAX_WEIGHT = 2.0
REDUCE_BELOW = 0.99
GAP_SESSIONS = 14
SPECIAL_CLOSURES = ((2018, 12, 5), (2025, 1, 9))


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> int:
    """Day of the month of the n-th given weekday (Monday = 0)."""
    first = pd.Timestamp(year=year, month=month, day=1)
    return 1 + (weekday - first.day_of_week) % 7 + 7 * (n - 1)


def _observed(year: int, month: int, day: int) -> tuple[int, int]:
    """A fixed-date holiday moved off the weekend (Saturday back, Sunday forward)."""
    date = pd.Timestamp(year=year, month=month, day=day)
    if date.day_of_week == 5:
        date = date - pd.Timedelta(days=1)
    elif date.day_of_week == 6:
        date = date + pd.Timedelta(days=1)
    return date.month, date.day


def _good_friday(year: int) -> tuple[int, int]:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month, day = divmod(h + el - 7 * m + 114, 31)
    date = pd.Timestamp(year=year, month=month, day=day + 1) - pd.Timedelta(days=2)
    return date.month, date.day


def _holidays(year: int) -> set[tuple[int, int]]:
    days = {
        (1, _nth_weekday(year, 1, 0, 3)),                           # Martin Luther King
        (2, _nth_weekday(year, 2, 0, 3)),                           # Presidents' Day
        _good_friday(year),
        (5, 31 - pd.Timestamp(year=year, month=5, day=31).day_of_week),  # Memorial Day
        _observed(year, 7, 4),
        (9, _nth_weekday(year, 9, 0, 1)),                           # Labor Day
        (11, _nth_weekday(year, 11, 3, 4)),                         # Thanksgiving
        _observed(year, 12, 25),
    }
    # New Year's Day moves to Monday from a Sunday, but not back from a Saturday.
    new_year = pd.Timestamp(year=year, month=1, day=1).day_of_week
    if new_year != 5:
        days.add((1, 2 if new_year == 6 else 1))
    if year >= 2022:
        days.add(_observed(year, 6, 19))
    return days


def _is_pre_holiday(session: pd.Timestamp) -> bool:
    day = pd.Timestamp(year=session.year, month=session.month, day=session.day)
    following = day + pd.Timedelta(days=1)
    while (
        following.day_of_week >= 5
        or (following.month, following.day) in _holidays(following.year)
        or (following.year, following.month, following.day) in SPECIAL_CLOSURES
    ):
        following = following + pd.Timedelta(days=1)
    gap = (following - day).days
    ordinary_weekend = day.day_of_week == 4 and gap == 3
    return gap >= 2 and not ordinary_weekend


def _signals(closes: pd.Series, decision: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    """Entry and exit conditions per session, with ``decision`` as that day's close."""
    change = decision - closes.shift(1)
    past = closes.diff()
    prior_gain = past.clip(lower=0.0).ewm(alpha=RSI_ALPHA, adjust=False).mean().shift(1)
    prior_loss = (-past).clip(lower=0.0).ewm(alpha=RSI_ALPHA, adjust=False).mean().shift(1)
    # The second session has no previous average: its own change seeds it.
    prior_gain = prior_gain.fillna(change.clip(lower=0.0))
    prior_loss = prior_loss.fillna((-change).clip(lower=0.0))
    gain = RSI_ALPHA * change.clip(lower=0.0) + (1.0 - RSI_ALPHA) * prior_gain
    loss = RSI_ALPHA * (-change).clip(lower=0.0) + (1.0 - RSI_ALPHA) * prior_loss
    total = gain + loss
    rsi = (100.0 * gain / total.where(total > 0.0)).fillna(50.0)

    trend = (closes.shift(1).rolling(TREND_SESSIONS - 1).sum() + decision) / TREND_SESSIONS
    short = (closes.shift(1).rolling(EXIT_SESSIONS - 1).sum() + decision) / EXIT_SESSIONS
    entry_ok = (rsi < RSI_ENTRY) & (decision > trend)
    exit_ok = decision > short
    return entry_ok.to_numpy(), exit_ok.to_numpy()


def _gap_down(opens: pd.Series, closes: pd.Series) -> np.ndarray:
    """O <= C x (1 - u) per session, using only earlier sessions for C and u."""
    move = (closes / opens - 1.0).abs()
    u = move.shift(1).rolling(GAP_SESSIONS).mean()
    return (opens <= closes.shift(1) * (1.0 - u)).to_numpy()


def _open_at_previous_close(
    sessions: pd.DatetimeIndex,
    entry_ok: np.ndarray,
    exit_ok: np.ndarray,
    gap_down: np.ndarray,
) -> bool:
    """Replay the rules over the completed sessions, starting flat."""
    is_open = False
    for k in range(len(sessions) - 1):
        if is_open:
            gap_exit = bool(gap_down[k]) and not _is_pre_holiday(sessions[k])
            if gap_exit or exit_ok[k]:
                is_open = False
        elif entry_ok[k]:
            is_open = True
    return is_open


def _entry_weight(closes: np.ndarray) -> float:
    returns = closes[1:] / closes[:-1] - 1.0
    a = float(np.std(returns[-SHORT_VOL:], ddof=1))
    if not np.isfinite(a) or a <= 0.0:
        return 1.0
    h = 1.0
    if len(returns) >= LONG_VOL:
        b = float(np.std(returns[-LONG_VOL:], ddof=1))
        if np.isfinite(b) and b > 0.0 and a / b >= VOL_RATIO:
            h = 2.0
    return float(min(MAX_WEIGHT, RISK_TARGET / (h * a)))


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    decision_times = ["09:31", "close-1"]
    bar = "1Min"
    fields = ["open", "close"]
    lookback = 260 * 390

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        at_open = ctx.time.hour == 9 and ctx.time.minute == 31
        held = float(ctx.holdings.get(TICKER, 0.0))
        if at_open and held <= 0.0:
            return None

        # One row per session: open, close and the close-1 price.
        stamps = prices.index.normalize()
        starts = np.flatnonzero(np.r_[True, stamps[1:] != stamps[:-1]])
        ends = np.r_[starts[1:], len(stamps)] - 1
        sessions = stamps[starts]
        if sessions[-1].date() != ctx.time.date():
            return None
        bar_open = prices["open"][TICKER].to_numpy()
        bar_close = prices["close"][TICKER].to_numpy()
        opens = pd.Series(bar_open[starts], index=sessions)
        closes = pd.Series(bar_close[ends], index=sessions)
        decision = pd.Series(bar_close[np.maximum(ends - 1, starts)], index=sessions)
        decision.iloc[-1] = closes.iloc[-1]  # the current price stands for today's close

        gap_down = _gap_down(opens, closes)

        if at_open:
            if gap_down[-1] and not _is_pre_holiday(sessions[-1]):
                return {TICKER: 0.0}
            return None

        if len(closes) < TREND_SESSIONS:
            return None
        entry_ok, exit_ok = _signals(closes, decision)

        if held > 0.0:
            if exit_ok[-1]:
                return {TICKER: 0.0}
            sessions_after = int((sessions > ctx.entry_date[TICKER].normalize()).sum())
            price = float(closes.iloc[-1])
            if sessions_after == 1 and price < REDUCE_BELOW * ctx.entry_price[TICKER]:
                return {TICKER: 0.5 * held}
            return None

        if not entry_ok[-1]:
            return None
        if (
            gap_down[-1]
            and not _is_pre_holiday(sessions[-1])
            and _open_at_previous_close(sessions, entry_ok, exit_ok, gap_down)
        ):
            return None  # the opening gap exit was triggered this session
        return {TICKER: _entry_weight(closes.to_numpy())}
