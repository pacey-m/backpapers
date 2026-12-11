"""Fading failed 20-day breakouts of dormant extremes (SPY, GLD, USO).

Paper: Krol, O. (2026), "Steretic Logic as a Risk Filter for Trend-Following
Trading Systems: Gains over Classical Rules and Limits of the Theory", Zenodo.
doi:10.5281/zenodo.24969583

Rules (meta.json "rules"):
1. Each ETF (SPY, GLD, USO) is traded independently on adjusted daily closes,
   and decisions are made every session.
2. Reference level: on session t-1 (the breakout day), let H be the maximum
   close over the 20 sessions t-21..t-2 and L the minimum close over the same
   20 sessions. Also record the session at which H (or L) was set.
3. Short signal at the close of session t: close(t-1) > H (a new 20-day closing
   high), close(t) < H (the breakout failed and closed back below the old high),
   and the session that set H is at least 10 sessions before t-1 (dormant
   level). Stop level S = close(t-1), the breakout extreme.
4. Long signal at the close of session t: close(t-1) < L, close(t) > L, and the
   session that set L is at least 10 sessions before t-1. Stop level
   S = close(t-1).
5. A new signal is taken only if the ETF has no open position. Ignore signals
   where the risk distance |close(t) - S| is zero.
6. Position size: risk 1% of NAV per trade. The weight is
   0.01 / (|close(t) - S| / close(t)), capped at 0.5 of NAV per ETF, signed
   negative for shorts and positive for longs. Unused capital stays in cash.
7. R is the distance |S - signal close|. The profit target is the signal close
   minus 2R for shorts, or plus 2R for longs.
8. Exits are checked on each session's close for an open position: close the
   position (weight 0) if the close is beyond the stop (above S for shorts,
   below S for longs), if the close reaches or passes the 2R target, or after
   20 sessions in the trade. Otherwise return no change.
9. Gross exposure is at most 1.5 (three ETFs at a 0.5 cap each).

Implementation notes
* No state is kept between calls. For an open position, the signal day is the
  session just before ``ctx.entry_date`` (orders fill at the next session's
  close), so the signal close is that session's close and S is the close one
  session earlier; R and the target are recomputed from them.
* If H (or L) occurs more than once in the 20-session window, the most recent
  occurrence sets its age. Age = (t-1) - index of the extreme, required >= 10.
* Stops and targets are close-based (checked on daily closes only).
* The 20-session time exit uses ``ctx.sessions_held`` (0 on the entry session),
  exiting once it reaches 20. If the signal day cannot be located in the window
  (should not happen with lookback 60), the position is closed.
* If an exit fires for an ETF, no new signal is taken for it the same day.
* Returns None when no ETF has an entry or exit.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 20
MIN_AGE = 10
RISK = 0.01
MAX_WEIGHT = 0.5
TARGET_R = 2.0
MAX_HOLD = 20


class Strategy(BaseStrategy):
    universe = ["SPY", "GLD", "USO"]
    rebalance = "D"
    lookback = 60

    def _signal(self, closes: np.ndarray) -> float:
        """Signed weight for a new signal at the last row, or 0.0 if none."""
        n = len(closes)
        if n < WINDOW + 2:
            return 0.0
        window = closes[n - WINDOW - 2 : n - 2]   # t-21 .. t-2
        breakout = closes[n - 2]                   # t-1
        close_t = closes[n - 1]                    # t
        if np.isnan(window).any() or math.isnan(breakout) or math.isnan(close_t):
            return 0.0
        start = n - WINDOW - 2
        hi = float(window.max())
        lo = float(window.min())
        hi_pos = start + len(window) - 1 - int(np.argmax(window[::-1]))
        lo_pos = start + len(window) - 1 - int(np.argmin(window[::-1]))
        stop = float(breakout)
        risk_dist = abs(float(close_t) - stop)
        if risk_dist == 0.0 or close_t <= 0.0:
            return 0.0
        size = min(RISK / (risk_dist / float(close_t)), MAX_WEIGHT)
        if breakout > hi and close_t < hi and (n - 2) - hi_pos >= MIN_AGE:
            return -size
        if breakout < lo and close_t > lo and (n - 2) - lo_pos >= MIN_AGE:
            return size
        return 0.0

    def _should_exit(self, ticker: str, closes: np.ndarray, prices: pd.DataFrame,
                     ctx: Context, held: float) -> bool:
        if ctx.sessions_held(ticker, prices) >= MAX_HOLD:
            return True
        entered = ctx.entry_date.get(ticker)
        pos = int(prices.index.searchsorted(entered)) if entered is not None else -1
        if pos < 2 or pos >= len(prices.index) or prices.index[pos] != entered:
            return True
        signal_close = float(closes[pos - 1])
        stop = float(closes[pos - 2])
        r = abs(stop - signal_close)
        close = float(closes[-1])
        if held < 0:
            target = signal_close - TARGET_R * r
            return close > stop or close <= target
        target = signal_close + TARGET_R * r
        return close < stop or close >= target

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            closes = prices[t].to_numpy(dtype=float)
            held = float(ctx.holdings.get(t, 0.0))
            if held != 0.0:
                if self._should_exit(t, closes, prices, ctx, held):
                    out[t] = 0.0
                    changed = True
                else:
                    out[t] = None
                continue
            w = self._signal(closes)
            if w != 0.0:
                out[t] = float(w)
                changed = True
        return out if changed else None
