"""Intraday continuation after the first break of an isolated old high or low.

Paper: Macharia, D. (2026), "The Merchant's Ledger of the Market: What One
Caravan, Two Machines and Four Million Tests Learned About Price, Crowds and
Time", Zenodo (working paper, not peer reviewed). doi:10.5281/zenodo.25613656

Rules (meta.json "rules"):
1. Use 15-minute regular-hours bars (26 per full session) for each of the eight
   ETFs: SPY, QQQ, IWM, GLD, SLV, USO, FXE, FXY. Each ETF is treated on its own.
2. Decide at every quarter hour from 09:45 to 15:45 US Eastern, using only bars
   completed at that time. Orders fill one minute later.
3. R is the median, over the previous 40 sessions (today excluded), of each
   session's high minus low.
4. A candidate old high is the high H of a bar from one of the previous 20
   sessions (today excluded) such that none of the 13 bars before it and none of
   the 13 bars after it has a higher high. The 13 bars may cross session
   boundaries, and all 13 later bars must already be completed. If equal highs
   fall within the same window, keep only the earliest.
5. The candidate is unbroken while no later bar has had a high strictly above H.
6. Long signal: the latest completed bar is the first bar since the candidate
   with a high above H, and that bar also closes above H.
7. Candidate old lows are defined the same way with bar lows (none lower within
   13 bars either side). Short signal: the latest completed bar is the first to
   trade strictly below the old low L, and it closes below L.
8. If an ETF gives a signal while it has no position, and the decision time is
   15:00 or earlier, enter at weight +0.125 (long) or -0.125 (short). Remember
   the signal bar's close P, the R of that day, and the entry time. If long and
   short signals occur on the same bar, do nothing.
9. A level that is crossed is used up, whether or not a trade was taken.
10. Exit (weight 0) at the first later decision time at which the latest bar
    close is at least 0.04 x R above or below P, or 240 minutes have passed
    since entry. Ignore new signals in an ETF while it holds a position.
11. At 15:45 close every position, so nothing is held overnight (on early-close
    days, close at the last available decision).
12. Each ETF has a fixed slot of 12.5% of NAV, so gross exposure is at most 100%.
    Unused capital stays in cash.

Implementation notes
* No state is kept. Levels are rebuilt from the bars on every call, so a level
  crossed by any earlier bar is never signalled again (rule 9).
* "Keep only the earliest" of equal highs: a candidate's high must be strictly
  above the 13 bars before it and at least equal to the 13 bars after it
  (mirrored for lows).
* If one bar crosses several levels, that is one signal; it is enough for the
  close to be beyond one of them.
* The signal bar is the last bar ending at or before the position's entry time.
  P is its close, and the 240 minutes are counted from its end (the entry
  decision; both entry and exit orders fill one minute after their decision).
  R is recomputed on the same day, so it equals the R of the entry day.
* Early closes (13:00) are the published NYSE ones: July 3 and December 24 when
  they fall Monday to Thursday, and the Friday after Thanksgiving. On those days
  the last decision used is 12:45.
* Missing bars are skipped. No entry is made unless the ETF's latest bar ends at
  the decision time, or until 40 prior sessions of bars are available.
* lookback = 1100 bars holds more than 40 full sessions plus today.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

R_SESSIONS = 40
LEVEL_SESSIONS = 20
SIDE_BARS = 13
EXIT_R = 0.04
MAX_HOLD = pd.Timedelta(minutes=240)
SLOT = 0.125
LAST_ENTRY = 15 * 60            # minutes after midnight, US Eastern
FLATTEN = 15 * 60 + 45
EARLY_FLATTEN = 12 * 60 + 45


def _early_close(day: pd.Timestamp) -> bool:
    """True on the NYSE's scheduled 13:00 closes."""
    if day.month == 11:
        return day.day_of_week == 4 and 23 <= day.day <= 29
    if (day.month, day.day) in ((7, 3), (12, 24)):
        return day.day_of_week <= 3
    return False


def _first_break(extreme: np.ndarray, close: float, first: int, stop: int) -> bool:
    """True if the last bar closes beyond an old high that no earlier bar had crossed.

    Candidates are bars in [first, stop). For old lows, pass the negated lows
    and the negated close.
    """
    n = len(extreme)
    first = max(first, SIDE_BARS)
    # All 13 later bars must be completed, and none of them can be the crossing bar.
    stop = min(stop, n - 1 - SIDE_BARS)
    if first >= stop:
        return False
    # since[i] = highest value from bar i up to the bar before the latest one.
    since = np.maximum.accumulate(extreme[: n - 1][::-1])[::-1]
    levels = extreme[first:stop]
    crossed_now = (levels >= since[first:stop]) & (levels < close)
    for i in first + np.flatnonzero(crossed_now):
        if extreme[i] > extreme[i - SIDE_BARS:i].max():
            return True
    return False


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "IWM", "GLD", "SLV", "USO", "FXE", "FXY"]
    rebalance = "I"
    lookback = 1100
    decision_times = [f"{m // 60:02d}:{m % 60:02d}" for m in range(9 * 60 + 45, FLATTEN + 1, 15)]
    bar = "15Min"
    fields = ["high", "low", "close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        now = ctx.time
        today = now.normalize()
        minute = now.hour * 60 + now.minute
        flatten = minute >= (EARLY_FLATTEN if _early_close(today) else FLATTEN)

        days = prices.index.normalize()
        session_ids = days.factorize()[0]
        target: dict[str, float | None] = {t: None for t in self.universe}

        for ticker in self.universe:
            held = ctx.holdings.get(ticker, 0.0) != 0.0
            if flatten:
                if held:
                    target[ticker] = 0.0
                continue
            if not held and minute > LAST_ENTRY:
                continue

            high = prices["high"][ticker].to_numpy(dtype=float)
            low = prices["low"][ticker].to_numpy(dtype=float)
            close = prices["close"][ticker].to_numpy(dtype=float)
            valid = np.isfinite(high) & np.isfinite(low) & np.isfinite(close)
            if not valid.any():
                continue
            high, low, close = high[valid], low[valid], close[valid]
            times = prices.index[valid]
            ids = session_ids[valid]

            # First bar of each session, and the number of sessions before today.
            starts = np.flatnonzero(np.r_[True, ids[1:] != ids[:-1]])
            prior = int((days[valid][starts] < today).sum())
            if prior < R_SESSIONS:
                continue
            ranges = np.maximum.reduceat(high, starts) - np.minimum.reduceat(low, starts)
            r = float(np.median(ranges[prior - R_SESSIONS:prior]))

            if held:
                signal_bar = int(times.searchsorted(ctx.entry_date[ticker], side="right")) - 1
                signal_time = times[signal_bar]
                moved = abs(close[-1] - close[signal_bar]) >= EXIT_R * r
                expired = now - signal_time >= MAX_HOLD
                overnight = signal_time.normalize() != today
                if moved or expired or overnight:
                    target[ticker] = 0.0
                continue

            if times[-1] != now:
                continue
            first = int(starts[prior - LEVEL_SESSIONS])
            stop = int(starts[prior])  # today's first bar
            long_signal = _first_break(high, close[-1], first, stop)
            short_signal = _first_break(-low, -close[-1], first, stop)
            if long_signal != short_signal:
                target[ticker] = SLOT if long_signal else -SLOT

        if all(weight is None for weight in target.values()):
            return None
        return target
