"""Weekly EUR/USD breakout fade with a trailing stop (traded through FXE).

Paper: Temnov, G. (2015), "Analysis of Ornstein-Uhlenbeck process stopped at
maximum drawdown and application to trading strategies with trailing stops",
arXiv:1507.01610.

Rules (meta.json "rules"):
1. Trade only FXE, using 30-minute bars of regular US hours. Decide at 10:00,
   10:30, 11:00 and so on every 30 minutes up to 15:30, and once more one minute
   before the close. Each order fills one minute after the decision. One pip of
   EUR/USD is taken as 0.01 USD of the FXE share price.
2. For each calendar week, set the zero level Z to FXE's closing price on the
   last session of the previous week.
3. At each decision time, if no position has yet been opened this week: go short
   if the price is at or above Z + U pips; go long if the price is at or below
   Z - D pips. Whichever level is reached first decides the direction. At most
   one position is opened per week.
4. An open position is closed at the first decision time at which either exit is
   met. Trailing stop: a long closes when the price is TS pips or more below the
   highest decision-time price since entry (entry price included); a short closes
   when the price is TS pips or more above the lowest. Profit target: close when
   the price has moved PC pips or more in the position's favour from the entry
   price. The price at the entry decision is the entry price.
5. Any position still open is closed at the decision one minute before the close
   on the last session of the week, and no new position is opened at that time.
   Between events the position is held unchanged, including overnight.
6. The position is +100% of NAV in FXE when long and -100% when short; otherwise
   the portfolio is in cash.
7. For each calendar year N, choose (U, D, TS, PC) once, using only the bars of
   year N-1: simulate rules 2 to 5 on each week of year N-1 and take the set with
   the largest mean weekly price return, counting weeks without a trade as zero.
   Search U and D over 15, 20, 25, 30, 35, 40, 45 and 50 pips, TS over 40, 45,
   50, 55, 60 and 65 pips, and PC over 45, 50, 55, 60, 65 and 70 pips. Use the
   chosen set for all of year N.

Implementation notes
* The price at a decision time is the close of the latest completed 30-minute
  bar. At "close-1" this is the bar ending 30 minutes before the close, so it is
  the same price as at the previous decision. The closing bar of a session is
  never a decision price (it is used only for Z).
* A week belongs to the year of its last session, both in the yearly fit and for
  choosing which year's parameters the current week uses. A week that straddles
  New Year therefore uses one set throughout.
* Ties in the fit go to the first set in ascending (U, D, TS, PC) order.
* Nothing is stored between calls: the parameters are refitted from the window
  and the current week is replayed at each decision. The fit is skipped while no
  price this week has reached the smallest entry level.
* A position left over from an earlier week is closed (or replaced by the new
  week's target) at the first decision of the new week.
* Stops and targets are checked at decision times only, not as resting orders.
* lookback = 6700 bars (over 510 sessions) covers the whole previous year, the
  current year to date and the close before the first week of the fit.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "FXE"
PIP = 0.01
TOL = 1e-9
ENTRY_LEVELS = np.arange(15, 55, 5) * PIP    # U and D
TRAIL_LEVELS = np.arange(40, 70, 5) * PIP    # TS
TARGET_LEVELS = np.arange(45, 75, 5) * PIP   # PC
REGULAR_CLOSE = 16 * 60                      # minutes after midnight, US Eastern
EARLY_CLOSE = 13 * 60


def _monday(day: np.ndarray | int) -> np.ndarray | int:
    """The Monday of the week of a day number (day 0 = Thursday 1970-01-01)."""
    return day - (day + 3) % 7


def _best_parameters(paths: np.ndarray, zero: np.ndarray) -> tuple[float, float, float, float]:
    """(U, D, TS, PC) in dollars with the largest mean weekly return.

    ``paths`` is (weeks, decisions): each week's decision prices, padded with its
    last one, so that the last column is the forced exit.
    """
    n_weeks, n = paths.shape
    rows = np.arange(n_weeks)
    k = len(ENTRY_LEVELS)

    # First decision at which each entry level is reached (n = never).
    moves = paths - zero[:, None]
    up = moves >= ENTRY_LEVELS[:, None, None] - TOL
    down = -moves >= ENTRY_LEVELS[:, None, None] - TOL
    first_up = np.where(up.any(axis=2), up.argmax(axis=2), n)
    first_down = np.where(down.any(axis=2), down.argmax(axis=2), n)

    # Every possible entry: k shorts (one per U), then k longs (one per D).
    entry = np.concatenate([first_up, first_down])
    side = np.repeat([-1.0, 1.0], k)
    signed = side[:, None, None] * paths
    held = np.arange(n) >= entry[:, :, None]
    entry_price = paths[rows, np.minimum(entry, n - 1)]
    peak = np.maximum.accumulate(np.where(held, signed, -np.inf), axis=2)
    drop = peak - signed
    gain = signed - (side[:, None] * entry_price)[:, :, None]

    stop = drop[None] >= TRAIL_LEVELS[:, None, None, None] - TOL
    take = held[None] & (gain[None] >= TARGET_LEVELS[:, None, None, None] - TOL)
    stop[..., -1] = True
    take[..., -1] = True
    exit_col = np.minimum(stop.argmax(axis=3)[:, None], take.argmax(axis=3)[None])

    returns = side[:, None] * (paths[rows, exit_col] / entry_price - 1.0)
    returns = np.where(entry < n, returns, 0.0).transpose(2, 0, 1, 3)  # (entry, TS, PC, week)

    # For each (U, D), the level reached first decides the direction.
    short_first = first_up[:, None, :] < first_down[None, :, :]
    weekly = np.where(short_first[:, :, None, None, :], returns[:k][:, None], returns[k:][None])
    score = weekly.mean(axis=4)
    u, d, ts, pc = np.unravel_index(int(np.argmax(score)), score.shape)
    return float(ENTRY_LEVELS[u]), float(ENTRY_LEVELS[d]), float(TRAIL_LEVELS[ts]), float(TARGET_LEVELS[pc])


def _fit(close: np.ndarray, day: np.ndarray, week: np.ndarray, decision: np.ndarray,
         year: int) -> tuple[float, float, float, float] | None:
    """Fit on the completed weeks whose last session is in ``year``."""
    starts = np.flatnonzero(np.append(True, week[1:] != week[:-1]))
    ends = np.append(starts[1:], len(week)) - 1
    last_year = day[ends].astype("datetime64[D]").astype("datetime64[Y]").astype(np.int64) + 1970
    # The first week of the window is left out: it has no previous close.
    week_ids = week[starts[(last_year == year) & (starts > 0)]]
    selected = decision & np.isin(week, week_ids)
    if not selected.any():
        return None

    values = close[selected]
    ids, row, counts = np.unique(week[selected], return_inverse=True, return_counts=True)
    offsets = np.cumsum(counts) - counts
    paths = np.repeat(values[offsets + counts - 1][:, None], counts.max(), axis=1)
    paths[row, np.arange(len(values)) - offsets[row]] = values
    zero = close[np.searchsorted(week, ids) - 1]
    return _best_parameters(paths, zero)


def _replay(path: np.ndarray, zero: float, up: float, down: float, trail: float, target: float) -> float:
    """Position (+1, -1 or 0) after this week's decision prices so far."""
    side = 0.0
    entry = 0.0
    best = 0.0
    for price in path.tolist():
        if side == 0.0:
            if price - zero >= up - TOL:
                side = -1.0
            elif zero - price >= down - TOL:
                side = 1.0
            else:
                continue
            entry = price
            best = side * price
            continue
        best = max(best, side * price)
        if best - side * price >= trail - TOL or side * (price - entry) >= target - TOL:
            return 0.0  # closed, and no re-entry this week
    return side


class Strategy(BaseStrategy):
    universe = ["FXE"]
    rebalance = "I"
    bar = "30Min"
    decision_times = ["10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00",
                      "13:30", "14:00", "14:30", "15:00", "15:30", "close-1"]
    lookback = 6700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        current = float(np.sign(ctx.holdings.get(TICKER, 0.0)))
        # "close-1" is the only decision time at minute 59.
        week_over = ctx.is_week_end and ctx.time.minute == 59
        target = 0.0 if week_over else self._target(prices, ctx)
        if target == current:
            return None
        return {TICKER: target}

    def _target(self, prices: pd.DataFrame, ctx: Context) -> float:
        close = prices[TICKER].to_numpy(dtype=float)
        stamps = prices.index.to_numpy().astype("datetime64[m]").astype(np.int64)
        valid = np.isfinite(close)
        close, stamps = close[valid], stamps[valid]
        day = stamps // 1440
        minute = stamps % 1440
        week = _monday(day)

        date = ctx.date
        today = int(np.datetime64(date.strftime("%Y-%m-%d"), "D").astype(np.int64))
        first = int(np.searchsorted(week, _monday(today)))  # first bar of this week
        if first == 0 or first >= len(close):
            return 0.0

        # Decision prices: every bar except a session's closing bar.
        last_of_day = np.append(day[1:] != day[:-1], True)
        early_closing_bar = (minute == EARLY_CLOSE) & last_of_day & (day != today)
        decision = (minute < REGULAR_CLOSE) & ~early_closing_bar

        zero = float(close[first - 1])
        path = close[first:][decision[first:]]
        smallest = float(ENTRY_LEVELS[0]) - TOL
        if path.size == 0 or np.abs(path - zero).max() < smallest:
            return 0.0

        # Year of this week's last session: Friday's, or Thursday's if Friday is 1 January.
        friday = date + pd.Timedelta(days=4 - date.day_of_week)
        year = friday.year - 1 if (friday.month == 1 and friday.day == 1) else friday.year

        params = _fit(close[:first], day[:first], week[:first], decision[:first], year - 1)
        if params is None:
            return 0.0
        return _replay(path, zero, *params)
