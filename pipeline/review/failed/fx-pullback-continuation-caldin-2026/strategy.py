"""FX pullback continuation after a sweep (daily proxy).

Paper: Caldin, A. S. (2026), "CHAMPION PIPELINE v2 #5466: FAILS_BENCH ...",
E8 Intelligence Research, Zenodo. doi:10.5281/zenodo.24332727

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, USD_JPY. Decide each weekday on the
   daily close.
2. Trend: uptrend if close > 50-day simple moving average of closes, downtrend
   if close < it.
3. Long setup: uptrend, and within the last 5 sessions the close was below the
   lowest close of the 5 sessions before it (a sweep of the lows), and today's
   close > yesterday's close (resumption).
4. Short setup: mirror image. Downtrend, a close above the prior 5-session
   highest close within the last 5 sessions, and today's close < yesterday's
   close.
5. On a setup, open a position of +0.25 (long) or -0.25 (short) NAV in that
   pair, filled at the next close. Otherwise keep any existing position
   unchanged.
6. Exit to flat when the position has been held 10 sessions, when the close
   crosses the 50-day SMA against the position, or when the close is 2 times
   the 14-day average absolute daily close change against the entry price.
7. A pair can hold one position at a time. Gross exposure is at most 1.0.

Implementation notes
* "Within the last 5 sessions": any day d in t-4..t whose close is below
  (above) the min (max) of the 5 closes d-5..d-1.
* The current position and its entry come from ctx.holdings, ctx.entry_date and
  ctx.entry_price (no state is kept). Sessions held = rows of the window after
  the entry session (same as ctx.sessions_held).
* The stop distance is 2 x the mean of |daily close change| over the 14 changes
  ending at the entry session (the fill session in ctx.entry_date). If the
  window does not reach back far enough, the latest 14 changes are used. It is
  a close-based stop, checked on daily closes only.
* A pair already holding a position is not re-entered or reversed; a new
  setup is only acted on when the pair is flat at the decision. A pair that
  exits on a given day does not open a new position on that same day.
* Four pairs at 0.25 each cap gross exposure at 1.0 (before price drift).
* Days with no entry or exit return None (no trade).
* All work is plain numpy on the window's values and int64 timestamps, so each
  call is cheap.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 50
SWEEP_WINDOW = 5
SWEEP_LOOKBACK = 5
ATR_DAYS = 14
ATR_MULT = 2.0
MAX_HOLD = 10
SIZE = 0.25


def _avg_abs_change(arr: np.ndarray) -> float:
    tail = arr[-(ATR_DAYS + 1):]
    return float(np.mean(np.abs(np.diff(tail))))


def _swept(arr: np.ndarray, low: bool) -> bool:
    need = SWEEP_WINDOW + SWEEP_LOOKBACK
    if len(arr) < need:
        return False
    seg = arr[-need:]
    for k in range(SWEEP_LOOKBACK, need):
        prior = seg[k - SWEEP_LOOKBACK:k]
        if low and seg[k] < prior.min():
            return True
        if not low and seg[k] > prior.max():
            return True
    return False


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "USD_JPY"]
    rebalance = "D"
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        if len(prices) < SMA_DAYS + 1:
            return None
        values = np.asarray(prices[self.universe].to_numpy(dtype=float))
        stamps = np.asarray(prices.index.asi8, dtype=np.int64)
        orders: dict[str, float | None] = {}
        changed = False
        for j, t in enumerate(self.universe):
            raw = values[:, j]
            mask = np.isfinite(raw)
            arr = raw[mask]
            ts = stamps[mask]
            if len(arr) < SMA_DAYS + 1:
                orders[t] = None
                continue
            close = float(arr[-1])
            prev = float(arr[-2])
            sma = float(arr[-SMA_DAYS:].mean())
            held = float(ctx.holdings.get(t, 0.0))

            if held != 0.0:
                side = 1.0 if held > 0 else -1.0
                entry_dt = ctx.entry_date.get(t)
                entry_px = ctx.entry_price.get(t)
                end = len(arr)
                held_sessions = 0
                if entry_dt is not None:
                    ev = int(pd.Timestamp(entry_dt).value)
                    held_sessions = int((stamps > ev).sum())
                    end = int(np.searchsorted(ts, ev, side="right"))
                exit_now = held_sessions >= MAX_HOLD
                if (side > 0 and close < sma) or (side < 0 and close > sma):
                    exit_now = True
                if not exit_now and entry_px is not None:
                    hist = arr[:end]
                    if len(hist) < ATR_DAYS + 1:
                        hist = arr
                    atr = _avg_abs_change(hist)
                    if atr > 0 and side * (close - float(entry_px)) <= -ATR_MULT * atr:
                        exit_now = True
                if exit_now:
                    orders[t] = 0.0
                    changed = True
                else:
                    orders[t] = None
                continue

            if close > sma and close > prev and _swept(arr, low=True):
                orders[t] = SIZE
                changed = True
            elif close < sma and close < prev and _swept(arr, low=False):
                orders[t] = -SIZE
                changed = True
            else:
                orders[t] = None

        return orders if changed else None
