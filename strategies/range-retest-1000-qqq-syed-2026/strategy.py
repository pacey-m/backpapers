"""10:00 range retest on the Nasdaq-100 (QQQ), intraday.

Paper: Syed, A. R. (2026), "The 10:00 Range Retest: An Original Intraday NAS100
Strategy - Definition and Quantitative Evaluation", Zenodo (working paper).
doi:10.5281/zenodo.24435864

Rules (meta.json "rules"):
1. Trade QQQ on 1-minute regular-session bars (New York time). Take at most one
   trade per session, long or short, and never hold a position overnight. Decide
   after each completed 1-minute bar from 10:31 up to one minute before the
   close; each order fills one minute later.
2. The range is made of the bars from 10:00 up to 10:30: H is their highest
   high, L their lowest low, W = H - L and M = (H + L) / 2. If W is zero or the
   bars are missing, do not trade that day.
3. The break is the first 1-minute bar starting at or after 10:30 that closes
   above H (direction D = +1) or below L (D = -1). The entry level E is H for a
   long and L for a short. The first break fixes the direction for the whole day.
4. The entry signal is the first bar after the break bar that trades back to E
   (low <= H for a long, high >= L for a short) and ends no later than 15:30.
   Enter in direction D at that decision. If an earlier bar after the break
   closed beyond the opposite edge (below L for a long, above H for a short),
   cancel the setup and do not trade that day.
5. Stop S: among two-bar fractal swing points formed since 9:30, take the most
   recent one at least 0.1 W beyond E (for a long, a swing low <= E - 0.1 W; for
   a short, a swing high >= E + 0.1 W). A swing low is a bar whose low is below
   the lows of the two bars before and the two bars after it, and a swing high is
   the mirror image, confirmed by bars completed before the retest bar. If there
   is none, S = M. S is never placed beyond the opposite edge (not below L for a
   long, not above H for a short). Risk per unit is r = |E - S|.
6. Target T: the candidate levels are the high and low of 9:30-10:00 today, the
   previous regular session's high and low, and today's high and low from 9:30
   through the retest bar. Take the nearest candidate in the trade direction
   that satisfies D x (level - E) >= 2 r. If none does, T = E + D x 3 r.
7. Position weight is D x min(2, 0.0025 x E / r), so that a move from E to the
   stop loses about 0.25% of NAV, with gross exposure capped at 200%. Keep the
   weight unchanged while the trade is open; all other capital stays in cash.
8. Exit to zero at the first decision where the stop has been touched (long: a
   low <= S; short: a high >= S, counting bars from the retest bar onward) or
   the target has been touched (long: a high >= T; short: a low <= T, counting
   only bars after the retest bar). Otherwise exit at the decision one minute
   before the close, so the order fills at the close. No re-entry that day.

Implementation notes
* Bars are indexed by their END time. The range is the bars ending 10:01 to
  10:30, the break bar ends 10:31 or later and the 9:30-10:00 levels come from
  the bars ending 9:31 to 10:00.
* The day's whole state (break, retest, stop, target) is recomputed from the
  bars at every decision, so no state is kept. An entry is sent only at the
  decision at which the retest bar completes, which gives one trade per day.
* Stops and targets are checked on completed 1-minute bars and filled one minute
  later. If the retest bar has itself touched S, the trade is still entered and
  is closed at the next decision.
* "The bars are missing" is read as no bar at all between 10:00 and 10:30.
* No entry is made at or after one minute before the close. Early (13:00) closes
  are identified from the published NYSE calendar: 3 July and 24 December when
  they fall Monday to Thursday, and the Friday after Thanksgiving.
* lookback = 780 one-minute bars (two full sessions), so the previous session's
  high and low are complete at every decision. If the window holds no earlier
  session, those two levels are omitted.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"

# Times are minutes after midnight, New York; bar times are bar END times.
OPEN = 9 * 60 + 30
RANGE_START = 10 * 60
RANGE_END = 10 * 60 + 30
FIRST_DECISION = 10 * 60 + 31
LAST_RETEST = 15 * 60 + 30
FULL_CLOSE = 16 * 60
EARLY_CLOSE = 13 * 60

SWING_BARS = 2
MIN_STOP_DISTANCE = 0.1      # in range widths W
MIN_TARGET_R = 2.0
FALLBACK_TARGET_R = 3.0
RISK_PER_TRADE = 0.0025
MAX_WEIGHT = 2.0


def _is_early_close(day: pd.Timestamp) -> bool:
    """True on the NYSE's scheduled 13:00 closes."""
    if (day.month == 7 and day.day == 3) or (day.month == 12 and day.day == 24):
        return day.day_of_week <= 3
    return day.month == 11 and day.day_of_week == 4 and 23 <= day.day <= 29


def _setup(
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    minute: np.ndarray,
    previous_levels: list[float],
) -> tuple[int, int, float, float, float] | None:
    """Today's trade as (retest bar, D, E, S, T), or None if there is none yet."""
    in_range = (minute > RANGE_START) & (minute <= RANGE_END)
    if not in_range.any():
        return None
    top = float(high[in_range].max())
    bottom = float(low[in_range].min())
    width = top - bottom
    if width <= 0.0:
        return None

    breaks = np.flatnonzero((minute > RANGE_END) & ((close > top) | (close < bottom)))
    if len(breaks) == 0:
        return None
    first_break = int(breaks[0])
    direction = 1 if close[first_break] > top else -1
    entry = top if direction == 1 else bottom
    opposite = bottom if direction == 1 else top

    after = first_break + 1
    touched = low[after:] <= entry if direction == 1 else high[after:] >= entry
    hits = np.flatnonzero(touched)
    if len(hits) == 0:
        return None
    retest = after + int(hits[0])
    if minute[retest] > LAST_RETEST:
        return None
    if np.any(direction * (close[after:retest] - opposite) < 0.0):
        return None

    # Stop: most recent swing low (long) or swing high (short). Multiplying by the
    # direction turns both into "a local minimum of x".
    x = low if direction == 1 else -high
    limit = direction * entry - MIN_STOP_DISTANCE * width
    stop = (top + bottom) / 2.0
    # The last confirming bar, j + SWING_BARS, must come before the retest bar.
    for j in range(retest - SWING_BARS - 1, SWING_BARS - 1, -1):
        if x[j] > limit:
            continue
        before = x[j - SWING_BARS:j]
        following = x[j + 1:j + SWING_BARS + 1]
        if x[j] < before.min() and x[j] < following.min():
            stop = direction * float(x[j])
            break
    stop = max(stop, bottom) if direction == 1 else min(stop, top)
    risk = abs(entry - stop)
    if risk <= 0.0:
        return None

    levels = list(previous_levels)
    opening = (minute > OPEN) & (minute <= RANGE_START)
    if opening.any():
        levels += [float(high[opening].max()), float(low[opening].min())]
    levels += [float(high[:retest + 1].max()), float(low[:retest + 1].min())]
    reachable = [v for v in levels if direction * (v - entry) >= MIN_TARGET_R * risk]
    if reachable:
        target = min(reachable, key=lambda v: direction * (v - entry))
    else:
        target = entry + direction * FALLBACK_TARGET_R * risk

    return retest, direction, entry, stop, target


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    decision_times = [
        f"{m // 60:02d}:{m % 60:02d}" for m in range(FIRST_DECISION, FULL_CLOSE - 1)
    ] + ["close-1"]
    bar = "1Min"
    fields = ["high", "low", "close"]
    lookback = 780

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        now = ctx.time
        now_minute = now.hour * 60 + now.minute
        close_minute = EARLY_CLOSE if _is_early_close(now) else FULL_CLOSE
        held = ctx.holdings.get(TICKER, 0.0) != 0.0

        if now_minute >= close_minute - 1:
            return {TICKER: 0.0} if held else None
        if not held and now_minute > LAST_RETEST:
            return None

        days = prices.index.normalize()
        is_today = np.asarray(days == days[-1])
        if days[-1].date() != now.date():
            return {TICKER: 0.0} if held else None

        all_high = prices["high"][TICKER].to_numpy(dtype=float)
        all_low = prices["low"][TICKER].to_numpy(dtype=float)
        high = all_high[is_today]
        low = all_low[is_today]
        close = prices["close"][TICKER].to_numpy(dtype=float)[is_today]
        today_index = prices.index[is_today]
        minute = np.asarray(today_index.hour * 60 + today_index.minute)

        previous_levels: list[float] = []
        earlier = np.asarray(days < days[-1])
        if earlier.any():
            is_previous = np.asarray(days == days[earlier][-1])
            previous_levels = [
                float(np.nanmax(all_high[is_previous])),
                float(np.nanmin(all_low[is_previous])),
            ]

        setup = _setup(high, low, close, minute, previous_levels)
        if setup is None:
            return {TICKER: 0.0} if held else None
        retest, direction, entry, stop, target = setup

        if not held:
            # Enter only as the retest bar completes: never a second trade.
            if minute[retest] != now_minute:
                return None
            size = min(MAX_WEIGHT, RISK_PER_TRADE * entry / abs(entry - stop))
            return {TICKER: float(direction * size)}

        if direction == 1:
            stopped = np.any(low[retest:] <= stop)
            reached = np.any(high[retest + 1:] >= target)
        else:
            stopped = np.any(high[retest:] >= stop)
            reached = np.any(low[retest + 1:] <= target)
        return {TICKER: 0.0} if stopped or reached else None
