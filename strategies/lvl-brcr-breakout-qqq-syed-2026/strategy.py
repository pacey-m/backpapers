"""Lvl BRCR: four price reactions at key daily levels (15-minute QQQ and SPY).

Paper: Syed, A. R. (2026), "Lvl BRCR: Breakout, Retest, Continuation and
Rejection at Key Daily Levels - An Original Intraday Strategy and Indicator:
Definition and Multi-Timeframe Evaluation on NAS100", Zenodo.
doi:10.5281/zenodo.24500635

Rules (meta.json "rules"):
1. Trade QQQ and SPY independently, each with its own levels, setup states,
   trade counter and position. All prices are from regular hours (09:30-16:00
   US Eastern), and a day means one regular session.
2. Build everything on 15-minute bars. Decide at the close of each completed bar
   (09:45, ..., 15:45), with orders filling one minute later. Decide once more at
   close-1 only to flatten positions.
3. Ten levels: the high and low of the previous session and of the sessions two
   and three days back; today's open; and the high, low and midpoint of the
   new-week opening gap (last close of the previous week, first open of this
   week).
4. ATR is Wilder's 14-bar ATR on the 15-minute bars, including the signal bar.
   One tick is 0.01 USD. All setups are judged on completed bars. Shorts mirror
   every long rule.
5. Breakout (long): close more than 2 ticks above a level, previous close at or
   below it, range at least 1.0 ATR, close - open at least 60% of the range.
   Stop = low - 0.3 ATR. It arms the level for the next 36 bars for Retest and
   Continuation, whether or not it was traded.
6. Failed breakout: if, after a long breakout, a bar closes at least 2 ticks
   below the level, cancel its follow-ups and block new breakouts at that level,
   in either direction, for the next 12 bars.
7. Retest (long): breakout armed, at least two closes above the level (breakout
   bar included) before the current bar, current low within 4 ticks above the
   level or lower, close above the level and above the open.
   Stop = min(low, level) - 0.3 ATR.
8. Continuation (long): breakout armed. Track the highest high since the
   breakout bar. A pullback is one or more later bars that do not exceed that
   high and whose lows all stay more than 4 ticks above the level. Signal when a
   bar closes above that high and above its open.
   Stop = lowest low of the pullback - 0.3 ATR.
9. Rejection (long): with the previous close at or above a level, a bar trades
   below it (a sweep). Within that bar or the next 10, a bar closes back above
   the level and above its open. Stop = lowest low of the sweep - 0.3 ATR.
   Abandon the sweep if price falls more than 2.5 ATR below the level or the
   10 bars pass.
10. One open trade per symbol, at most 3 trades per symbol per day, one trade per
    level per day. Skip a signal whose stop distance from the signal close
    exceeds 2.5 ATR or is not positive. Priority on one bar: Breakout, Retest,
    Continuation, Rejection, then levels in the order listed.
11. Entry at the signal bar's close. |weight| = 0.01 x entry / |entry - stop|,
    capped at 1.0 per symbol; positive long, negative short.
12. R = |entry - stop|. Targets are the other key levels in the trade direction
    between 1R and 8R, nearest first, up to three at least 0.25R apart. If none,
    use 1R, 2R, 3R. If the furthest is closer than 2R, add a 2R target, or
    replace the furthest with it if there are already three.
13. Split the position equally across the targets. On each later completed bar,
    check the stop first (close everything); otherwise close one part for each
    target reached. After the first target, move the stop to the entry price
    from the next bar.
14. Close any open position at close-1. Reset all setup states, blocks, used
    levels and trade counts at the start of each session.

Implementation notes and choices where the rules are silent
* No state is kept between calls: today's bars are replayed from the open, which
  rebuilds setups, trades, stops and targets. Orders are sent only for events on
  the latest bar. A position that the replay does not have is closed.
* Stops and targets are judged on the 15-minute bar's range and filled one minute
  after the bar closes, not at the stop or target price.
* Shorts are computed by negating prices (high and low swap) and applying the
  long rules.
* A failed breakout is detected only while that breakout is armed. The block
  covers the 12 bars after the failure bar, not the failure bar itself.
* A pullback that comes within 4 ticks of the level stays invalid until a new
  extreme is made.
* "One trade per level" covers both directions. "Other key levels" excludes the
  level that gave the signal. If a signal is skipped, the next one in priority
  order can be taken.
* ATR is seeded at the first bar of the session eight sessions back, so it is the
  same at every decision of a day.
* close-1 is recognised by its minute (59). On early-close days (3 July,
  24 December, the day after Thanksgiving) any decision from 13:00 on also only
  flattens.
* A kept position can drift above its cap; a new order in the other symbol is
  trimmed if needed to keep gross exposure at most 2.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FIELDS = ["open", "high", "low", "close"]
DECISION_TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in range(9 * 60 + 45, 15 * 60 + 46, 15)]

TICK = 0.01
ATR_BARS = 14
ATR_SESSIONS = 8          # prior sessions used to seed and run the ATR
LEVEL_SESSIONS = 3

MIN_RANGE_ATR = 1.0
MIN_BODY = 0.60
BREAK_TICKS = 2
FAIL_TICKS = 2
TOUCH_TICKS = 4
ARMED_BARS = 36
BLOCK_BARS = 12
RETEST_CLOSES = 2
SWEEP_BARS = 10
SWEEP_MAX_ATR = 2.5
STOP_ATR = 0.3

MAX_TRADES = 3
MAX_RISK_ATR = 2.5
RISK_PER_TRADE = 0.01
MAX_WEIGHT = 1.0
MAX_GROSS = 2.0

MIN_TARGET_R = 1.0
MAX_TARGET_R = 8.0
TARGET_GAP_R = 0.25
FAR_TARGET_R = 2.0
MAX_TARGETS = 3

BREAKOUT, RETEST, CONTINUATION, REJECTION = 0, 1, 2, 3


class _Armed:
    """An armed breakout, in direction-adjusted prices (long logic)."""

    def __init__(self, bar: int, high: float) -> None:
        self.bar = bar
        self.closes = 1          # closes beyond the level, breakout bar included
        self.high = high         # highest high since the breakout bar
        self.pull_low = math.inf
        self.pull_bars = 0
        self.pull_ok = True


class _Trade:
    """An open trade; entry, stop and targets are direction-adjusted."""

    def __init__(self, side: int, weight: float, entry: float, stop: float,
                 targets: list[float]) -> None:
        self.side = side
        self.weight = weight
        self.entry = entry
        self.stop = stop
        self.targets = targets
        self.parts = len(targets)

    def signed_weight(self) -> float:
        return self.side * self.weight * len(self.targets) / self.parts


def _is_early_close(when: pd.Timestamp) -> bool:
    if (when.month, when.day) in ((7, 3), (12, 24)):
        return True
    return when.month == 11 and when.day_of_week == 4 and 23 <= when.day <= 29


def _wilder_atr(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> list[float]:
    previous = np.concatenate(([np.nan], close[:-1]))
    true_range = np.fmax(high - low, np.fmax(np.abs(high - previous), np.abs(low - previous)))
    atr = [math.nan] * len(true_range)
    value = float(true_range[:ATR_BARS].mean())
    atr[ATR_BARS - 1] = value
    for k in range(ATR_BARS, len(true_range)):
        value = (value * (ATR_BARS - 1) + float(true_range[k])) / ATR_BARS
        atr[k] = value
    return atr


def _targets(entry: float, risk: float, side: int, levels: list[float], used_level: int) -> list[float]:
    distances = sorted(
        side * level - entry
        for j, level in enumerate(levels)
        if j != used_level and MIN_TARGET_R * risk <= side * level - entry <= MAX_TARGET_R * risk
    )
    kept: list[float] = []
    for distance in distances:
        if len(kept) < MAX_TARGETS and (not kept or distance - kept[-1] >= TARGET_GAP_R * risk):
            kept.append(distance)
    if not kept:
        kept = [1.0 * risk, 2.0 * risk, 3.0 * risk]
    elif kept[-1] < FAR_TARGET_R * risk:
        if len(kept) < MAX_TARGETS:
            kept.append(FAR_TARGET_R * risk)
        else:
            kept[-1] = FAR_TARGET_R * risk
    return [entry + distance for distance in kept]


def _replay(bars: list[list[float]], previous_close: list[float], atr: list[float],
            levels: list[float]) -> tuple[_Trade | None, bool, bool]:
    """Run today's bars; return the open trade and whether the last bar entered or exited."""
    armed: dict[tuple[int, int], _Armed] = {}
    sweeps: dict[tuple[int, int], tuple[int, float]] = {}
    failed: dict[int, int] = {}
    used: set[int] = set()
    trades = 0
    trade: _Trade | None = None
    entered = False
    exited = False

    for k, (open_, high, low, close) in enumerate(bars):
        entered = False
        exited = False
        band = atr[k]

        # Exits first: stop, then targets.
        if trade is not None:
            top = high if trade.side == 1 else -low
            bottom = low if trade.side == 1 else -high
            if bottom <= trade.stop:
                trade = None
                exited = True
            else:
                remaining = [t for t in trade.targets if top < t]
                if len(remaining) < len(trade.targets):
                    exited = True
                    trade.targets = remaining
                    trade.stop = trade.entry
                    if not remaining:
                        trade = None

        # Setup states and signals: (setup, level index, side, direction-adjusted stop).
        signals: list[tuple[int, int, int, float]] = []
        for i, level in enumerate(levels):
            blocked = i in failed and k - failed[i] <= BLOCK_BARS
            for side in (1, -1):
                key = (i, side)
                lv = side * level
                o = side * open_
                c = side * close
                pc = side * previous_close[k]
                h = high if side == 1 else -low
                lo = low if side == 1 else -high

                state = armed.get(key)
                if state is not None and k - state.bar > ARMED_BARS:
                    del armed[key]
                    state = None
                if state is not None and c <= lv - FAIL_TICKS * TICK:
                    failed[i] = k
                    del armed[key]
                    state = None

                if state is not None:
                    if (state.closes >= RETEST_CLOSES and lo <= lv + TOUCH_TICKS * TICK
                            and c > lv and c > o):
                        signals.append((RETEST, i, side, min(lo, lv) - STOP_ATR * band))
                    if state.pull_bars > 0 and state.pull_ok and c > state.high and c > o:
                        signals.append((CONTINUATION, i, side, state.pull_low - STOP_ATR * band))
                    if c > lv:
                        state.closes += 1
                    if h > state.high:
                        state.high = h
                        state.pull_low = math.inf
                        state.pull_bars = 0
                        state.pull_ok = True
                    else:
                        state.pull_bars += 1
                        state.pull_low = min(state.pull_low, lo)
                        if lo <= lv + TOUCH_TICKS * TICK:
                            state.pull_ok = False

                span = h - lo
                if (not blocked and c > lv + BREAK_TICKS * TICK and pc <= lv
                        and span >= MIN_RANGE_ATR * band and c - o >= MIN_BODY * span):
                    signals.append((BREAKOUT, i, side, lo - STOP_ATR * band))
                    armed[key] = _Armed(k, h)

                sweep = sweeps.get(key)
                if sweep is not None and k - sweep[0] > SWEEP_BARS:
                    del sweeps[key]
                    sweep = None
                if sweep is None and pc >= lv and lo < lv:
                    sweep = (k, lo)
                if sweep is not None:
                    extreme = min(sweep[1], lo)
                    if lo < lv - SWEEP_MAX_ATR * band:
                        sweeps.pop(key, None)
                    elif c > lv and c > o:
                        signals.append((REJECTION, i, side, extreme - STOP_ATR * band))
                        sweeps.pop(key, None)
                    else:
                        sweeps[key] = (sweep[0], extreme)

        # Entry: the first acceptable signal in priority order.
        if trade is None and trades < MAX_TRADES:
            for _, i, side, stop in sorted(signals):
                if i in used:
                    continue
                entry = side * close
                risk = entry - stop
                if not 0.0 < risk <= MAX_RISK_ATR * band:
                    continue
                weight = min(RISK_PER_TRADE * close / risk, MAX_WEIGHT)
                trade = _Trade(side, weight, entry, stop, _targets(entry, risk, side, levels, i))
                trades += 1
                used.add(i)
                entered = True
                break

    return trade, entered, exited


class Strategy(BaseStrategy):
    universe = ["QQQ", "SPY"]
    rebalance = "I"
    lookback = 300
    decision_times = DECISION_TIMES + ["close-1"]
    bar = "15Min"
    fields = ["open", "high", "low", "close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        now = ctx.time
        if now is None:
            return None
        if now.minute == 59 or (_is_early_close(now) and now.hour >= 13):
            return {s: 0.0 for s in self.universe} if ctx.holdings else None

        codes, days = pd.factorize(prices.index.normalize())
        mondays = days - pd.to_timedelta(days.day_of_week, unit="D")
        week_of_row = np.asarray(mondays.to_numpy())[codes]

        changes: dict[str, float] = {}
        for symbol in self.universe:
            target = self._target(symbol, prices, ctx, codes, week_of_row)
            if target is not None:
                changes[symbol] = target
        if not changes:
            return None

        kept = sum(abs(ctx.holdings.get(s, 0.0)) for s in self.universe if s not in changes)
        room = max(MAX_GROSS - kept, 0.0)
        result: dict[str, float | None] = {s: None for s in self.universe}
        for symbol, target in changes.items():
            result[symbol] = float(math.copysign(min(abs(target), room), target))
        return result

    def _target(self, symbol: str, prices: pd.DataFrame, ctx: Context,
                codes: np.ndarray, week_of_row: np.ndarray) -> float | None:
        """New target weight for ``symbol``, or None to keep its position."""
        values = np.column_stack([prices[f][symbol].to_numpy(dtype=float) for f in FIELDS])
        valid = np.isfinite(values).all(axis=1)
        if not valid.any():
            return None
        values = values[valid]
        codes = codes[valid]
        week_of_row = week_of_row[valid]

        # Act only if the symbol has the bar that has just completed.
        last = prices.index[valid][-1]
        now = ctx.time
        if (last.date(), last.hour, last.minute) != (now.date(), now.hour, now.minute):
            return None

        sessions = np.unique(codes)
        if len(sessions) <= LEVEL_SESSIONS:
            return None

        levels: list[float] = []
        for code in sessions[-LEVEL_SESSIONS - 1:-1][::-1]:
            session = values[codes == code]
            levels += [float(session[:, 1].max()), float(session[:, 2].min())]
        today_start = int(np.argmax(codes == sessions[-1]))
        levels.append(float(values[today_start, 0]))

        this_week = week_of_row == week_of_row[-1]
        week_start = int(np.argmax(this_week))
        if week_start > 0:
            last_close = float(values[week_start - 1, 3])
            first_open = float(values[week_start, 0])
            gap_high = max(last_close, first_open)
            gap_low = min(last_close, first_open)
            levels += [gap_high, gap_low, (gap_high + gap_low) / 2.0]

        first_session = sessions[max(len(sessions) - ATR_SESSIONS - 1, 0)]
        atr_start = int(np.argmax(codes == first_session))
        atr = _wilder_atr(values[atr_start:, 1], values[atr_start:, 2], values[atr_start:, 3])

        trade, entered, exited = _replay(
            values[today_start:].tolist(),
            values[today_start - 1:-1, 3].tolist(),
            atr[today_start - atr_start:],
            levels,
        )

        held = ctx.holdings.get(symbol, 0.0)
        if entered and trade is not None:
            return float(trade.signed_weight())
        if exited:
            if trade is not None and held * trade.side > 0.0:
                return float(trade.signed_weight())
            return 0.0
        if trade is None and held != 0.0:
            return 0.0
        return None
