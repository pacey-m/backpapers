"""Earnings-season-only momentum long-short (Anomalies and News proxy).

Paper: Engelberg, J., McLean, R. D. and Pontiff, J. (2018), "Anomalies and
News", Journal of Finance. doi:10.1111/jofi.12718

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time), adjusted
   daily closes.
2. Active window: a session is active if its calendar date falls in
   Jan 15 - Feb 15, Apr 15 - May 15, Jul 15 - Aug 15 or Oct 15 - Nov 15
   (inclusive). The portfolio is therefore out of the market (cash) roughly
   60% of the time.
3. Signal: for each stock, 12-1 momentum = close[t-21] / close[t-252] - 1,
   using sessions. Drop stocks with missing history.
4. On the first active session of each window (the first session on or after
   the start date), rank stocks by the signal. Go long the top decile with
   equal weights summing to +1.0 and short the bottom decile with equal weights
   summing to -1.0 (gross exposure 2.0).
5. Hold the positions unchanged (return no change) through the window.
   Re-rank and rebalance only on the first session of each window. Stocks
   removed from the index while held are dropped and their weight is not
   reallocated.
6. On the first session after the window ends (a session whose date is outside
   every window), set all weights to 0 and stay in cash until the next window.

Implementation notes
* Window membership uses the calendar date of the decision session. A session
  is the first of its window when it is active and the previous session in
  ``prices`` is not.
* Outside the windows the strategy returns {} (all weights 0) whenever it still
  holds anything, which covers the first session after a window; otherwise it
  returns None (no trade).
* Inside a window, after the first session, it returns None. Stocks that leave
  the index are sold by the engine; their weight is not reallocated.
* close[t] is the last row, so close[t-21] is row -22 and close[t-252] is row
  -253; stocks with a missing or non-positive price at either point are dropped
  (this skips stocks with fewer than 253 sessions of history).
* Decile size k = floor(n / 10) of the n stocks with a valid signal (at least
  1). Ties are broken by ticker so the result is deterministic.
* Each leg's weights are scaled by (1 - 1e-12) so that floating-point rounding
  can never push gross exposure above the 2.0 limit.
* If the backtest starts in the middle of a window, nothing is held until the
  next window's first session (the rules rank only on first sessions).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOWS = [(115, 215), (415, 515), (715, 815), (1015, 1115)]  # (month*100+day) inclusive
SKIP = 21
LOOKBACK_SESSIONS = 252
DECILE = 0.10
SAFETY = 1.0 - 1e-12


def _active(ts: pd.Timestamp) -> bool:
    md = ts.month * 100 + ts.day
    return any(lo <= md <= hi for lo, hi in WINDOWS)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today_active = _active(ctx.date)
        if not today_active:
            return {} if len(ctx.holdings) > 0 else None

        if len(prices) < 2 or _active(prices.index[-2]):
            return None  # mid-window: hold unchanged
        if len(prices) < LOOKBACK_SESSIONS + 1:
            return {}

        recent = prices.iloc[-(SKIP + 1)]
        past = prices.iloc[-(LOOKBACK_SESSIONS + 1)]
        valid = recent.notna() & past.notna() & (recent > 0) & (past > 0)
        signal = (recent[valid] / past[valid] - 1.0).astype(float)
        signal = signal[signal.map(math.isfinite)]

        n = len(signal)
        if n < 2:
            return {}
        k = max(1, int(math.floor(n * DECILE)))

        items = [(str(t), float(v)) for t, v in signal.items()]
        longs = [t for t, _ in sorted(items, key=lambda x: (-x[1], x[0]))[:k]]
        shorts = [t for t, _ in sorted(items, key=lambda x: (x[1], x[0]))[:k]]

        w = SAFETY / k
        out: dict[str, float] = {t: w for t in longs}
        for t in shorts:
            out[t] = -w
        return out
