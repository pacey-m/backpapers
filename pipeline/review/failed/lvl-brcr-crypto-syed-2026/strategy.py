"""Lvl BRCR: breakout, retest, continuation and rejection at key daily levels (BTC and ETH, 15-minute).

Paper: Syed, A. R. (2026), "Lvl BRCR: Breakout, Retest, Continuation and Rejection
at Key Daily Levels - An Original Intraday Strategy and Indicator: Definition and
Multi-Timeframe Evaluation on NAS100", Zenodo. doi:10.5281/zenodo.24500635

Rules (meta.json "rules"):
1. Run separately on BTC-USD and ETH-USD 15-minute bars. Decide at the close of
   every 15-minute bar (UTC decision times "00:15", "00:30", ..., "23:45",
   "close"). Positions may be long or short. All clock times below are New York
   time with daylight saving, converted from the UTC bar times. A tick is 0.01 USD
   (our choice).
2. A trading day runs from 18:00 New York to the next 18:00, seven days a week
   (weekends included is our choice). At each bar the levels are: the high and low
   of each of the previous three completed trading days (PDH, PDL, PDH-2, PDL-2,
   PDH-3, PDL-3) and the daily open DO, the open of the first bar at 18:00 of the
   current trading day.
3. Add three new-week opening gap levels. Crypto never closes, so (our choice) the
   Friday close is the close of the bar ending Friday 17:00 New York and the week's
   first open is the open of the bar starting Sunday 18:00. The levels are the
   higher of the two prices, the lower, and their midpoint. They apply from Sunday
   18:00 until the next week's gap forms. This gives ten levels in all.
4. ATR is the 14-period Average True Range of the 15-minute bars with Wilder
   smoothing, including the current bar.
5. Breakout, long, at level v: the previous close is at or below v, the close is at
   least 2 ticks above v, high minus low is at least 1.0 ATR, and close minus open
   is at least 0.6 times high minus low. Stop = bar low minus 0.3 ATR. The short is
   the mirror image (previous close at or above v, stop = bar high plus 0.3 ATR).
   Every such bar arms that level and direction for follow-ups, whether or not a
   trade is opened.
6. An armed breakout expires 36 bars after the breakout bar. It fails if a later
   bar closes at least 2 ticks back through the level. A failure disarms it and
   blocks new breakouts at that level, in both directions (our choice), for the
   next 12 bars.
7. Retest, long, on an armed breakout: at least two closes above v have occurred
   before this bar, counting the breakout bar (our choice). This bar's low is at or
   below v plus 4 ticks, it closes above v, and it closes above its open. Stop =
   min(bar low, v) minus 0.3 ATR. Shorts mirror this.
8. Continuation, long, on an armed breakout: after the breakout bar there has been
   a pullback, meaning at least one bar whose high did not exceed the highest high
   since the breakout (our choice). Every low since the breakout bar has stayed
   above v plus 4 ticks (our choice of "clear"). This bar closes above the highest
   high of the earlier bars since the breakout and above its open. Stop = lowest
   low of the pullback minus 0.3 ATR. Shorts mirror this.
9. Rejection, long, at level v: a bar arms it when the previous close is above v
   and the bar's low goes below v. From that bar through the next 10 bars (same-bar
   signal is our choice), signal on the first bar that closes above v and above its
   open. Stop = lowest low since arming minus 0.3 ATR. Disarm if price goes more
   than 2.5 ATR below v (current ATR) or the 10 bars pass. The short mirrors this,
   arming from below.
10. Every entry bar must close in the trade direction. Per instrument, allow one
    open trade at a time, at most 3 trades per trading day, and one trade per level
    per trading day (identify a level by its name, e.g. PDH). Skip a trade whose
    risk (absolute entry close minus stop) exceeds 2.5 ATR, which does not use up
    the level. If several signals occur on one bar, take the first valid one in the
    order breakout, retest, continuation, rejection, then level order PDH, PDL,
    PDH-2, PDL-2, PDH-3, PDL-3, DO, gap high, gap low, gap midpoint (our choice).
11. Size each trade to risk 1% of the account: absolute weight = 0.01 x entry
    close / risk, capped at 1.0 per instrument (the cap is our choice). The sign
    gives the direction. Capital not in a position stays in cash.
12. Targets, fixed at entry: take the other nine levels lying 1R to 8R from the
    entry in the trade direction (R = risk). Going outward from the nearest, keep
    up to three that are at least 0.25R apart. If none qualifies, use 1R, 2R and
    3R. If the furthest target is below 2R, add a 2R target, or replace the furthest
    with it if there are already three or the two are less than 0.25R apart (our
    choice). Split the position equally among the targets.
13. Manage from the bar after entry. First check the stop: if a long's bar low is
    at or below the stop (short: high at or above), close all that remains.
    Otherwise, for each target reached by the bar's high (short: low), close that
    equal portion. After the first target is hit, the stop moves to the entry
    price, effective from the next bar (our choice).
14. At the decision on the bar ending 23:45 New York, close any open position, and
    open no new trade on that bar (our choice). Entries are allowed on all other
    bars, including a bar on which an earlier trade has just closed (our choice).

Implementation notes
* Stateless: every call replays the whole state machine from just after the 23:45
  exit two days earlier (two to three days of bars), starting flat with nothing
  armed. Armed states last at most 36 bars and trade counts reset each trading day,
  so this is enough warm-up.
* Stops and targets are checked on completed 15-minute bars and filled by the
  engine one minute later, not at the stop or target price.
* A bar belongs to the trading day of the last 18:00 New York at or before its
  start. A missing bar is skipped; if the Friday 17:00 or Sunday 18:00 bar is
  missing, the nearest earlier / later bar is used. If the 23:45 bar is missing,
  the position is closed anyway.
* No trade and no rejection arm before all ten levels exist.
* Armed states keep the level price they had when armed. A new breakout of the
  same level and direction re-arms it. The 12-bar block starts on the bar after
  the failure.
* A continuation stop uses the lowest low among the pullback bars.
* A rejection arm is not re-armed while active, and is dropped once it signals
  (taken or not). The depth limit is checked before the signal.
* If long and short signals tie on setup and level, the long is taken first.
  A trade with zero or negative risk is skipped.
* The weight is fixed at entry and scaled by the fraction of targets still open.
  A coin with no change on the current bar is returned as None (kept). Its target
  is re-sent only if drift would push gross exposure above the engine's limit.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COINS = ["BTC-USD", "ETH-USD"]
DECISION_TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in range(15, 1440, 15)] + ["close"]
NEW_YORK = "America/New_York"
BAR = pd.Timedelta(minutes=15)

TICK = 0.01
EPS = 1e-9
ATR_PERIOD = 14

BREAKOUT_TICKS = 2
BREAKOUT_RANGE_ATR = 1.0
BREAKOUT_BODY = 0.6
BREAKOUT_LIFE = 36
FAIL_TICKS = 2
BLOCK_BARS = 12
RETEST_TICKS = 4
RETEST_MIN_CLOSES = 2
REJECT_BARS = 10
REJECT_DEPTH_ATR = 2.5
STOP_ATR = 0.3

MAX_TRADES_PER_DAY = 3
MAX_RISK_ATR = 2.5
RISK_PER_TRADE = 0.01
MAX_WEIGHT = 1.0
MAX_GROSS = 2.0

MIN_TARGET_R = 1.0
MAX_TARGET_R = 8.0
TARGET_GAP_R = 0.25
MAX_TARGETS = 3

REPLAY_DAYS = 2
EXIT_MINUTE = 23 * 60 + 45          # New York wall-clock minute of the daily exit bar
DAY_MINUTES = 1440
WEEK_MINUTES = 7 * DAY_MINUTES
DAY_SHIFT = 6 * 60                  # 18:00 + 6 h = midnight
WEEK_ANCHOR = 3 * DAY_MINUTES + 18 * 60   # Sunday 1970-01-04 18:00, minutes since epoch
FRIDAY_CLOSE = 5 * DAY_MINUTES - 60       # Friday 17:00, minutes after Sunday 18:00


def _wall_minutes(utc_times: pd.DatetimeIndex) -> np.ndarray:
    """New York wall-clock time as whole minutes since 1970-01-01."""
    local = utc_times.tz_convert(NEW_YORK).tz_localize(None)
    return local.to_numpy().astype("datetime64[m]").astype(np.int64)


def _daily_levels(
    o: np.ndarray, h: np.ndarray, l: np.ndarray, smin: np.ndarray
) -> tuple[list[int], list[list[float] | None]]:
    """Trading-day number of each bar, and PDH..PDL-3 and DO for each trading day."""
    day = (smin + DAY_SHIFT) // DAY_MINUTES
    starts = np.concatenate(([0], np.flatnonzero(np.diff(day)) + 1))
    sizes = np.diff(np.concatenate((starts, [len(day)])))
    day_pos = np.repeat(np.arange(len(starts)), sizes).tolist()
    highs = np.maximum.reduceat(h, starts).tolist()
    lows = np.minimum.reduceat(l, starts).tolist()
    opens = o[starts].tolist()
    levels: list[list[float] | None] = []
    for j in range(len(starts)):
        if j < 4:       # the window's first day may be cut off, so it is never used
            levels.append(None)
        else:
            levels.append([highs[j - 1], lows[j - 1], highs[j - 2], lows[j - 2],
                           highs[j - 3], lows[j - 3], opens[j]])
    return day_pos, levels


def _weekly_gaps(o: np.ndarray, c: np.ndarray, smin: np.ndarray) -> list[tuple[int, list[float]]]:
    """(first bar of the week, [gap high, gap low, gap midpoint]) for each gap."""
    week = (smin - WEEK_ANCHOR) // WEEK_MINUTES
    gaps: list[tuple[int, list[float]]] = []
    for first in (np.flatnonzero(np.diff(week)) + 1).tolist():
        friday_close = WEEK_ANCHOR + (int(week[first]) - 1) * WEEK_MINUTES + FRIDAY_CLOSE
        before = np.flatnonzero(smin[:first] + 15 <= friday_close)
        if before.size == 0:
            continue
        friday = float(c[before[-1]])
        sunday = float(o[first])
        high, low = max(friday, sunday), min(friday, sunday)
        gaps.append((first, [high, low, (high + low) / 2.0]))
    return gaps


def _target_distances(levels: list[float], own: int, side: int, close: float, risk: float) -> list[float]:
    """Distances from the entry (in the trade direction) of the targets, nearest first."""
    distances = sorted(
        side * (v - close)
        for j, v in enumerate(levels)
        if j != own and MIN_TARGET_R * risk <= side * (v - close) <= MAX_TARGET_R * risk
    )
    kept: list[float] = []
    for d in distances:
        if not kept or d - kept[-1] >= TARGET_GAP_R * risk - EPS:
            kept.append(d)
            if len(kept) == MAX_TARGETS:
                break
    if not kept:
        return [risk, 2.0 * risk, 3.0 * risk]
    two_r = 2.0 * risk
    if kept[-1] < two_r:
        if len(kept) == MAX_TARGETS or two_r - kept[-1] < TARGET_GAP_R * risk:
            kept[-1] = two_r
        else:
            kept.append(two_r)
    return kept


def _replay(
    o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray, smin: np.ndarray, emin: np.ndarray
) -> tuple[float, bool]:
    """Target weight after the last bar, and whether the position changed on that bar."""
    n = len(c)
    prev_close = np.concatenate((c[:1], c[:-1]))
    true_range = np.maximum(h - l, np.maximum(np.abs(h - prev_close), np.abs(l - prev_close)))
    atr = pd.Series(true_range).ewm(alpha=1.0 / ATR_PERIOD, adjust=False).mean().to_numpy()

    day_pos, day_levels = _daily_levels(o, h, l, smin)
    gaps = _weekly_gaps(o, c, smin)

    segment = (emin + (DAY_MINUTES - 1 - EXIT_MINUTE)) // DAY_MINUTES   # changes after 23:45
    start = max(int(np.searchsorted(segment, segment[-1] - REPLAY_DAYS)), 1)

    opens, highs, lows, closes = o.tolist(), h.tolist(), l.tolist(), c.tolist()
    atrs = atr.tolist()
    segments = segment.tolist()
    exit_bars = (emin % DAY_MINUTES == EXIT_MINUTE).tolist()

    # armed breakouts: (level, side) -> [v, bar, closes beyond, best, pulled back, pullback low, clear]
    armed: dict[tuple[int, int], list] = {}
    # armed rejections: (level, side) -> [v, bar, worst price since arming]; prices signed by side
    rejects: dict[tuple[int, int], list] = {}
    blocked = [-1] * 10

    current_day = -1
    trades_today = 0
    used: set[int] = set()

    # open trade; entry-side prices are signed (multiplied by side)
    side = 0
    stop = 0.0
    entry = 0.0
    targets: list[float] = []
    n_targets = 1
    weight = 0.0
    trade_segment = 0

    gap_pointer = -1
    changed = False

    for i in range(start, n):
        op, hi, lo, cl, a = opens[i], highs[i], lows[i], closes[i], atrs[i]
        prev = closes[i - 1]
        changed = False

        if day_pos[i] != current_day:
            current_day = day_pos[i]
            trades_today = 0
            used = set()

        while gap_pointer + 1 < len(gaps) and gaps[gap_pointer + 1][0] <= i:
            gap_pointer += 1
        daily = day_levels[current_day]
        levels = None if daily is None or gap_pointer < 0 else daily + gaps[gap_pointer][1]

        # 1. manage the open trade: daily exit, then stop, then targets
        if side != 0:
            favourable = hi if side > 0 else -lo
            adverse = lo if side > 0 else -hi
            if exit_bars[i] or segments[i] != trade_segment or adverse <= stop:
                side = 0
                changed = True
            else:
                remaining = [t for t in targets if favourable < t]
                if len(remaining) < len(targets):
                    targets = remaining
                    stop = entry            # first tested on the next bar
                    changed = True
                    if not targets:
                        side = 0

        # candidates: (setup rank, level, long-before-short, side, signed stop)
        candidates: list[tuple[int, int, int, int, float]] = []

        # 2. follow-ups on armed breakouts (retest, continuation)
        failed: list[int] = []
        for key in list(armed):
            k, s = key
            state = armed[key]
            v, born, n_beyond, best, pulled, pull_low, clear = state
            if i - born > BREAKOUT_LIFE:
                del armed[key]
                continue
            sv, sc = s * v, s * cl
            if sc <= sv - FAIL_TICKS * TICK + EPS:
                del armed[key]
                failed.append(k)
                continue
            favourable = hi if s > 0 else -lo
            adverse = lo if s > 0 else -hi
            near = sv + RETEST_TICKS * TICK + EPS
            clear = clear and adverse > near
            if s * (cl - op) > 0:
                order = 0 if s > 0 else 1
                if n_beyond >= RETEST_MIN_CLOSES and adverse <= near and sc > sv:
                    candidates.append((1, k, order, s, min(adverse, sv) - STOP_ATR * a))
                if pulled and clear and sc > best:
                    candidates.append((2, k, order, s, pull_low - STOP_ATR * a))
            if sc > sv:
                state[2] = n_beyond + 1
            if favourable <= best:
                state[4] = True
                state[5] = min(pull_low, adverse)
            else:
                state[3] = favourable
            state[6] = clear

        # 3. new breakouts
        bar_range = hi - lo
        if (levels is not None and cl != op and bar_range >= BREAKOUT_RANGE_ATR * a
                and abs(cl - op) >= BREAKOUT_BODY * bar_range):
            s = 1 if cl > op else -1
            favourable = hi if s > 0 else -lo
            adverse = lo if s > 0 else -hi
            for k, v in enumerate(levels):
                if i <= blocked[k]:
                    continue
                if s * (prev - v) <= 0 and s * (cl - v) >= BREAKOUT_TICKS * TICK - EPS:
                    armed[(k, s)] = [v, i, 1, favourable, False, float("inf"), True]
                    candidates.append((0, k, 0 if s > 0 else 1, s, adverse - STOP_ATR * a))
        for k in failed:
            blocked[k] = i + BLOCK_BARS

        # 4. rejections: update active arms, then arm new ones
        finished: set[tuple[int, int]] = set()
        for key in list(rejects):
            k, s = key
            v, born, worst = rejects[key]
            if i - born > REJECT_BARS:
                del rejects[key]
                continue
            adverse = lo if s > 0 else -hi
            worst = min(worst, adverse)
            sv = s * v
            if adverse < sv - REJECT_DEPTH_ATR * a:
                del rejects[key]
                finished.add(key)
            elif s * cl > sv and s * (cl - op) > 0:
                candidates.append((3, k, 0 if s > 0 else 1, s, worst - STOP_ATR * a))
                del rejects[key]
                finished.add(key)
            else:
                rejects[key][2] = worst

        if levels is not None:
            for k, v in enumerate(levels):
                if lo < v < prev:
                    s = 1
                elif prev < v < hi:
                    s = -1
                else:
                    continue
                key = (k, s)
                if key in rejects or key in finished:
                    continue
                adverse = lo if s > 0 else -hi
                sv = s * v
                if adverse < sv - REJECT_DEPTH_ATR * a:
                    continue
                if s * cl > sv and s * (cl - op) > 0:
                    candidates.append((3, k, 0 if s > 0 else 1, s, adverse - STOP_ATR * a))
                else:
                    rejects[key] = [v, i, adverse]

        # 5. entry
        if (candidates and side == 0 and levels is not None and not exit_bars[i]
                and trades_today < MAX_TRADES_PER_DAY):
            for _, k, _, s, signed_stop in sorted(candidates):
                if k in used:
                    continue
                risk = s * cl - signed_stop
                if not 0.0 < risk <= MAX_RISK_ATR * a:
                    continue
                side = s
                entry = s * cl
                stop = signed_stop
                targets = [entry + d for d in _target_distances(levels, k, s, cl, risk)]
                n_targets = len(targets)
                weight = min(RISK_PER_TRADE * cl / risk, MAX_WEIGHT)
                trade_segment = segments[i]
                trades_today += 1
                used.add(k)
                changed = True
                break

    if side == 0:
        return 0.0, changed
    return float(side * weight * len(targets) / n_targets), changed


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "15Min"
    fields = ["open", "high", "low", "close"]
    # 14 days of 15-minute bars: the replay, plus the weekly gap in force when it starts
    lookback = 1350

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        index = prices.index
        ends = index.tz_localize("UTC") if index.tz is None else index.tz_convert("UTC")
        emin = _wall_minutes(ends)
        smin = _wall_minutes(ends - BAR)

        decision = None
        exit_time = False
        if ctx.time is not None:
            stamp = pd.Timestamp(ctx.time)
            decision = stamp.tz_localize("UTC") if stamp.tz is None else stamp.tz_convert("UTC")
            local = decision.tz_convert(NEW_YORK)
            exit_time = local.hour * 60 + local.minute == EXIT_MINUTE

        out: dict[str, float | None] = {}
        target: dict[str, float] = {}
        for coin in COINS:
            columns = [prices[name][coin].to_numpy(dtype=float) for name in self.fields]
            valid = np.isfinite(columns[0])
            for column in columns[1:]:
                valid = valid & np.isfinite(column)
            rows = np.flatnonzero(valid)

            target[coin] = 0.0
            changed = False
            if rows.size >= 2:
                o, h, l, c = (column[rows] for column in columns)
                target[coin], changed = _replay(o, h, l, c, smin[rows], emin[rows])
                # a change on an older bar was already sent at that bar's decision
                if decision is not None and decision - ends[rows[-1]] >= BAR:
                    changed = False

            held = ctx.holdings.get(coin, 0.0)
            if held != 0.0 and (exit_time or target[coin] == 0.0):
                out[coin] = 0.0
            elif changed:
                out[coin] = target[coin]
            else:
                out[coin] = None

        if all(value is None for value in out.values()):
            return None

        gross = sum(
            abs(ctx.holdings.get(coin, 0.0)) if value is None else abs(value)
            for coin, value in out.items()
        )
        if gross > MAX_GROSS:
            for coin in COINS:
                if out[coin] is None and ctx.holdings.get(coin, 0.0) != 0.0:
                    out[coin] = target[coin]
        return out
