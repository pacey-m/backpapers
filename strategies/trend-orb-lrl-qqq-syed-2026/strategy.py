"""Trend-filtered opening-range breakout with a liquidity-path filter (QQQ).

Paper: Syed, A. R. (2026), "Tested Combo v2: Trend Opening-Range Breakout and
Noise-Band Momentum with Liquidity-Path and Displacement Filters - Signal Rules,
Mathematics and Trade-by-Trade Validation on NAS100", Zenodo working paper.
doi:10.5281/zenodo.24501219

Rules (meta.json "rules"):
1. Data: QQQ regular-session 30-minute bars (09:30-16:00 New York time; the bars
   open at 09:30, 10:00, ..., 15:30) with open, high, low and close. The daily
   close of a session is the close of its 15:30 bar.
2. Daily trend: compute the 20-session simple moving average of daily closes
   ending yesterday (the last 20 completed sessions). The trend is +1 if
   yesterday's close is above that average and -1 otherwise. A session needs at
   least 20 completed prior sessions to trade.
3. Opening range: ORH and ORL are the high and low of the 09:30-10:00 bar.
   Range middle M = (ORH + ORL) / 2.
4. Breakout detection: decisions are made at 10:30, 11:00, 11:30 and 12:00, each
   using the bar that has just closed (the bars opening at 10:00, 10:30, 11:00
   and 11:30). The first of these bars whose close is above ORH (direction +1)
   or below ORL (direction -1) is the day's only breakout. Later breakouts that
   day are ignored. If no bar closes outside the range by the 12:00 decision,
   the day is not traded.
5. If the breakout direction differs from the daily trend, no trade is taken
   that day.
6. If the direction agrees with the trend: entry reference E = the breakout
   bar's close, stop S = M, risk rho = |E - S|, and target T = E + 2 * direction * rho.
7. Key levels for the liquidity-path filter: the previous session's
   regular-hours high and low, plus the previous session's point of control
   (POC), value-area high (VAH) and value-area low (VAL) from a time-at-price
   profile.
8. Profile construction: use rows of 0.10 USD. Each of the previous session's 13
   30-minute bars adds one count to every row between floor(low/0.10) and
   floor(high/0.10) inclusive. The POC row is the row with the most counts; on a
   tie, take the row closest to the middle of the previous day's range. The POC
   level is that row's midpoint. Starting from the POC row, grow the value area
   one row at a time by adding whichever adjacent row (just above or just below
   the current area) has more counts, choosing the upper row on a tie, until the
   area holds at least 70% of all counts. VAH is the top edge of the highest
   included row and VAL is the bottom edge of the lowest included row.
9. Liquidity-path filter: count the key levels lying strictly between min(E, T)
   and max(E, T). If the count is 2 or more, skip the signal, and no other trade
   is taken that day.
10. Entry: if the signal passes the filter, set the QQQ weight to +1.0 for a long
    or -1.0 for a short (100% of NAV). The order fills one minute after the
    decision time.
11. Trade management: at every later half-hour decision time (from the next bar
    close through 15:30), look at the bar that has just closed. For a long, exit
    (weight 0) if its low is at or below S; otherwise exit if its high is at or
    above T. For a short, exit if its high is at or above S; otherwise exit if
    its low is at or below T. The stop is checked before the target. Exits fill
    one minute after the decision time.
12. End of day: any position still open is closed at the 'close-1' decision
    (15:59), so the strategy is flat overnight. At most one trade per day.
    Otherwise the capital stays in cash, which earns nothing.

Implementation notes
* No state is kept between calls: at every decision the day's signal (opening
  range, first breakout, trend, levels, filter) is recomputed from the bars in
  ``prices``, which is deterministic. Bars are indexed by their END time, so the
  09:30 bar ends 10:00 and the breakout bars end 10:30, 11:00, 11:30 and 12:00.
* Entry happens only at the decision whose just-closed bar is the breakout bar.
  At later decisions the open position is read from ``ctx.holdings``; if it is
  flat (already exited), nothing is done, so there is at most one trade a day.
* The 15:30 decision sees the bar opening 15:00 (the 15:30 bar is not complete
  yet); "close-1" simply flattens. On early-close days the clock-time decisions
  after the close are skipped by the engine and "close-1" still flattens.
* Daily closes are the close of each session's last bar (the 15:30 bar on full
  days, the last bar on early-close days). The previous session's profile uses
  all of its bars (13 on full days, fewer on early-close days).
* Row indices use floor(price / 0.10 + 1e-9) so that prices lying exactly on a
  row edge are not pushed into the row below by floating-point error. A POC tie
  that is also equidistant from the range middle goes to the lower row.
* If rho is 0, a needed bar is missing or a value is NaN, the day is not traded.
* lookback = 400 bars (about 30 sessions) covers the 20 prior sessions needed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
SMA_DAYS = 20
ROW = 0.10
VALUE_AREA = 0.70
REWARD_RISK = 2.0
MAX_LEVELS = 2
OPENING_BAR_END = 10 * 60                      # 09:30-10:00 bar ends 10:00
BREAKOUT_BAR_ENDS = (630, 660, 690, 720)       # bars ending 10:30 ... 12:00
HALF_HOUR_DECISIONS = set(range(630, 931, 30))  # 10:30 ... 15:30 in minutes


def _row(x: float) -> int:
    return int(math.floor(x / ROW + 1e-9))


def _profile(highs: np.ndarray, lows: np.ndarray, mid: float) -> tuple[float, float, float]:
    """Return (POC, VAH, VAL) of a time-at-price profile with 0.10 rows."""
    lo_rows = [_row(x) for x in lows]
    hi_rows = [_row(x) for x in highs]
    base = min(lo_rows)
    counts = np.zeros(max(hi_rows) - base + 1)
    for lo, hi in zip(lo_rows, hi_rows):
        counts[lo - base: hi - base + 1] += 1.0
    best = counts.max()
    candidates = [i for i in range(len(counts)) if counts[i] == best]
    poc = min(candidates, key=lambda i: (abs((base + i + 0.5) * ROW - mid), i))
    total = counts.sum()
    a = b = poc
    area = counts[poc]
    while area < VALUE_AREA * total:
        up = counts[b + 1] if b + 1 < len(counts) else None
        down = counts[a - 1] if a - 1 >= 0 else None
        if up is None and down is None:
            break
        if down is None or (up is not None and up >= down):
            b += 1
            area += counts[b]
        else:
            a -= 1
            area += counts[a]
    return (base + poc + 0.5) * ROW, (base + b + 1) * ROW, (base + a) * ROW


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    lookback = 400
    decision_times = ["10:30", "11:00", "11:30", "12:00", "12:30", "13:00",
                      "13:30", "14:00", "14:30", "15:00", "15:30", "close-1"]
    bar = "30Min"
    fields = ["high", "low", "close"]

    def _signal(self, prices: pd.DataFrame, today: pd.Timestamp):
        """Return (direction, breakout bar time, S, T) for today's trade, or None."""
        bars = pd.DataFrame({
            "high": prices["high"][TICKER],
            "low": prices["low"][TICKER],
            "close": prices["close"][TICKER],
        }).dropna()
        if bars.empty:
            return None
        day = bars.index.normalize()
        mod = bars.index.hour * 60 + bars.index.minute
        is_today = np.asarray(day == today)
        mod_arr = np.asarray(mod)

        opening = bars[is_today & (mod_arr == OPENING_BAR_END)]
        if len(opening) != 1:
            return None
        orh = float(opening["high"].iloc[0])
        orl = float(opening["low"].iloc[0])
        middle = (orh + orl) / 2.0

        candidates = bars[is_today & np.isin(mod_arr, BREAKOUT_BAR_ENDS)].sort_index()
        direction, bar_ts, entry = 0, None, float("nan")
        for ts, c in candidates["close"].items():
            if c > orh:
                direction, bar_ts, entry = 1, ts, float(c)
                break
            if c < orl:
                direction, bar_ts, entry = -1, ts, float(c)
                break
        if direction == 0:
            return None

        prior = bars[np.asarray(day < today)]
        daily = prior["close"].groupby(prior.index.normalize()).last()
        if len(daily) < SMA_DAYS:
            return None
        sma = float(daily.iloc[-SMA_DAYS:].mean())
        trend = 1 if float(daily.iloc[-1]) > sma else -1
        if direction != trend:
            return None

        stop = middle
        rho = abs(entry - stop)
        if not rho > 0.0:
            return None
        target = entry + REWARD_RISK * direction * rho

        prev = prior[np.asarray(prior.index.normalize() == daily.index[-1])]
        pdh = float(prev["high"].max())
        pdl = float(prev["low"].min())
        poc, vah, val = _profile(prev["high"].to_numpy(), prev["low"].to_numpy(),
                                 (pdh + pdl) / 2.0)
        lo, hi = min(entry, target), max(entry, target)
        crossed = sum(1 for lvl in (pdh, pdl, poc, vah, val) if lo < lvl < hi)
        if crossed >= MAX_LEVELS:
            return None
        return direction, bar_ts, stop, target

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        t = ctx.time
        held = float(ctx.holdings.get(TICKER, 0.0))
        now_min = t.hour * 60 + t.minute
        if now_min not in HALF_HOUR_DECISIONS:   # the "close-1" decision
            return {TICKER: 0.0} if held != 0.0 else None

        sig = self._signal(prices, t.normalize())
        if sig is None:
            return {TICKER: 0.0} if held != 0.0 else None
        direction, bar_ts, stop, target = sig
        last_ts = prices.index[-1]

        if held == 0.0:
            # Enter only at the decision whose just-closed bar is the breakout bar.
            return {TICKER: float(direction)} if last_ts == bar_ts else None
        if held * direction < 0.0:
            return {TICKER: 0.0}
        if last_ts <= bar_ts:
            return None

        h = float(prices["high"][TICKER].iloc[-1])
        l = float(prices["low"][TICKER].iloc[-1])
        if math.isnan(h) or math.isnan(l):
            return None
        if direction > 0:
            if l <= stop:          # stop checked first
                return {TICKER: 0.0}
            if h >= target:
                return {TICKER: 0.0}
        else:
            if h >= stop:
                return {TICKER: 0.0}
            if l <= target:
                return {TICKER: 0.0}
        return None
