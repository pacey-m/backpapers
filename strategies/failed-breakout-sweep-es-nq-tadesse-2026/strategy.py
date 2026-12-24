"""Failed-breakout liquidity-sweep reversal on ES and NQ futures.

Paper: Tadesse, N. (2026), "Why Most Retail Trading Strategies Fail: The Limits
of Mechanical Trading and the Possible Role of Discretion", SSRN.
doi:10.2139/ssrn.7806641

Rules (meta.json "rules"):
1. Markets: ES=F and NQ=F, each treated independently with a maximum absolute
   weight of 0.5 (total gross at most 1.0).
2. Each session t, for each market, compute H = the highest close and L = the
   lowest close over sessions t-21 to t-2 (20 sessions that exclude the two
   most recent closes).
3. Long signal (sweep of lows): close[t-1] < L and close[t] > L. Enter long
   with weight +0.5.
4. Short signal (sweep of highs): close[t-1] > H and close[t] < H. Enter short
   with weight -0.5.
5. If a position is open, ignore new signals for that market until it exits.
6. Exit after the position has been held for 5 sessions (return to weight 0).
   Also exit early if the close goes beyond the sweep extreme: a long exits if
   close < close[t-1], a short exits if close > close[t-1].
7. On days with no entry or exit, return no change. Flat otherwise; cash earns
   nothing.
8. The strategy is expected to be flat most of the time (signals are
   infrequent).

Implementation notes
* The current position is read from ctx.holdings; nothing is stored on self.
* "close[t-1]" in the early-exit rule is read as the sweep extreme: the close
  of the session before the signal session that triggered the entry (as the
  extraction notes specify), not the previous day's close. It is recovered
  without state: the signal session is the latest session before
  ctx.entry_date on which the entry signal of the position's direction fired,
  and the sweep extreme is the close one session before it. If no such signal
  is found in the window, the close two sessions before entry is used (signal
  at t, fill at the close of t+1 with EXEC_LAG = 1).
* "Held for 5 sessions" means ctx.sessions_held >= 5 (0 on the entry session);
  the exit order then fills at the next session's close.
* Both exits are close-based (daily settlement closes only). Prices are
  back-adjusted, but every comparison is within one ticker's series, so the
  scaling does not matter.
* lookback = 40 sessions: 22 rows for the signal plus room to locate the
  signal session behind a position that is at most a few sessions old.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RANGE_LEN = 20          # sessions t-21 .. t-2
WEIGHT = 0.5
HOLD_SESSIONS = 5
MIN_ROWS = RANGE_LEN + 2


def _signal_at(closes: pd.Series, j: int) -> int:
    """+1 (sweep of lows), -1 (sweep of highs) or 0 for the signal at row j."""
    if j < MIN_ROWS - 1:
        return 0
    window = closes.iloc[j - RANGE_LEN - 1:j - 1]   # rows j-21 .. j-2
    c_prev = float(closes.iloc[j - 1])
    c_now = float(closes.iloc[j])
    if window.isna().any() or math.isnan(c_prev) or math.isnan(c_now):
        return 0
    high = float(window.max())
    low = float(window.min())
    if c_prev < low and c_now > low:
        return 1
    if c_prev > high and c_now < high:
        return -1
    return 0


def _sweep_extreme(closes: pd.Series, entry: pd.Timestamp, direction: int) -> float | None:
    """Close of the session before the signal session behind this position."""
    if entry not in closes.index:
        return None
    pos_e = int(closes.index.get_loc(entry))
    for j in range(pos_e - 1, MIN_ROWS - 2, -1):
        if _signal_at(closes, j) == direction:
            return float(closes.iloc[j - 1])
    if pos_e >= 2:
        return float(closes.iloc[pos_e - 2])
    return None


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F"]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            closes = prices[t]
            held = ctx.holdings.get(t, 0.0)
            if held != 0.0:
                direction = 1 if held > 0 else -1
                exit_now = ctx.sessions_held(t, prices) >= HOLD_SESSIONS
                entry = ctx.entry_date.get(t)
                close_now = float(closes.iloc[-1])
                if not exit_now and entry is not None and not math.isnan(close_now):
                    extreme = _sweep_extreme(closes, entry, direction)
                    if extreme is not None and not math.isnan(extreme):
                        if direction > 0 and close_now < extreme:
                            exit_now = True
                        elif direction < 0 and close_now > extreme:
                            exit_now = True
                if exit_now:
                    out[t] = 0.0
                    changed = True
                else:
                    out[t] = None
            else:
                if len(closes) >= MIN_ROWS:
                    sig = _signal_at(closes, len(closes) - 1)
                    if sig != 0:
                        out[t] = float(sig * WEIGHT)
                        changed = True
                        continue
                out[t] = None
        return out if changed else None
