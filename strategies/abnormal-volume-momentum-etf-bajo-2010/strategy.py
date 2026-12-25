"""Abnormal volume price continuation on liquid ETFs.

Paper: Bajo, E. (2010), "The Information Content of Abnormal Trading Volume",
Journal of Business Finance & Accounting. doi:10.1111/j.1468-5957.2010.02197.x

Rules (meta.json "rules"):
1. Use one-day bars (open, high, low, close, volume) for the 20 listed ETFs.
   The function is called once per session at 'close', and orders fill at the
   next session's open.
2. For each ETF compute abnormal volume AV = today's volume divided by the
   average daily volume of the previous 60 sessions (excluding today). Compute
   the day's return as today's close divided by yesterday's close, minus 1.
3. Entry: if AV >= 2.0 and the absolute day return is at least 1.0%, go long
   when the return is positive and short when it is negative. A new signal on
   an ETF already held in the same direction resets its holding clock; an
   opposite signal flips the position.
4. Each position has weight +/-0.10 of NAV. If more than 10 positions would be
   open, keep the 10 with the highest AV. Gross exposure therefore stays at or
   below 1.0, and the rest is cash.
5. Exit: close each position 10 sessions after entry unless it has been renewed
   or flipped. On days without a signal, positions are unchanged.
6. Expect to be in cash or lightly invested for long stretches, since
   extreme-volume days occur only occasionally.

Implementation notes
* Intraday engine with 1Day bars and a single "close" decision; the day's bar
  (ending at the close) is the last row of ``prices``, so it is "today". Orders
  fill at the next session's open.
* An ETF without 60 prior sessions of volume (61 rows) gets no signal (AV is NaN).
* Holding clock: ``ctx.sessions_held`` counts daily bars since the fill at the
  open, so it is k at the close k sessions after entry; the position is closed
  when the clock reaches 10 (the exit fills at the following open, after 10
  sessions held). A renewal does not trade, so the engine's entry date is not
  reset: the clock is the smaller of ``ctx.sessions_held`` and the number of
  bars since the latest same-direction signal, recomputed from the window
  (no state is kept).
* A renewed position keeps its current (drifted) weight; it is returned as
  ``None`` and not re-traded. New and flipped positions get +/-0.10, exits 0.
* Cap ranking: today's signals rank by today's AV; positions kept without a
  signal today rank by the AV of their latest same-direction signal in the
  window (0 if none is found). Ties break by ticker. Positions outside the top
  10 are closed (or not opened).
* Returns ``None`` when nothing changes.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

AV_WINDOW = 60
AV_THRESHOLD = 2.0
MIN_ABS_RETURN = 0.01
HOLD_SESSIONS = 10
POSITION_WEIGHT = 0.10
MAX_POSITIONS = 10


class Strategy(BaseStrategy):
    universe = [
        "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLRE",
        "QQQ", "IWM", "EFA", "EEM", "TLT", "GLD", "SLV", "USO", "HYG", "LQD",
    ]
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        tickers = list(self.universe)
        close = prices["close"][tickers].astype(float)
        volume = prices["volume"][tickers].astype(float)

        prior_avg = volume.shift(1).rolling(AV_WINDOW, min_periods=AV_WINDOW).mean()
        av = (volume / prior_avg.where(prior_avg > 0)).to_numpy(dtype=float)
        ret = (close / close.shift(1) - 1.0).to_numpy(dtype=float)
        valid = np.isfinite(av) & np.isfinite(ret) & (av >= AV_THRESHOLD)
        signal = np.where(valid & (ret >= MIN_ABS_RETURN), 1,
                          np.where(valid & (ret <= -MIN_ABS_RETURN), -1, 0))
        n = len(close)
        if n < 2:
            return None

        # candidates: ticker -> (direction, ranking AV, action) ; action in {"keep", "set"}
        candidates: dict[str, tuple[int, float, str]] = {}
        for j, t in enumerate(tickers):
            held = float(ctx.holdings.get(t, 0.0))
            held_dir = 0 if held == 0.0 else (1 if held > 0 else -1)
            today_sig = int(signal[-1, j])
            if today_sig != 0:
                action = "keep" if today_sig == held_dir else "set"
                candidates[t] = (today_sig, float(av[-1, j]), action)
            elif held_dir != 0:
                clock = ctx.sessions_held(t, prices)
                rank_av = 0.0
                for pos in range(n - 2, max(n - 1 - HOLD_SESSIONS, -1), -1):
                    if int(signal[pos, j]) == held_dir:
                        clock = min(clock, n - 1 - pos)
                        rank_av = float(av[pos, j])
                        break
                if clock < HOLD_SESSIONS:
                    candidates[t] = (held_dir, rank_av if math.isfinite(rank_av) else 0.0, "keep")

        ranked = sorted(candidates.items(), key=lambda kv: (-kv[1][1], kv[0]))
        kept = dict(ranked[:MAX_POSITIONS])

        out: dict[str, float | None] = {}
        changed = False
        for t in tickers:
            held = float(ctx.holdings.get(t, 0.0))
            if t in kept:
                direction, _, action = kept[t]
                if action == "keep":
                    out[t] = None
                else:
                    out[t] = float(direction * POSITION_WEIGHT)
                    changed = True
            elif held != 0.0:
                out[t] = 0.0
                changed = True
        if not changed:
            return None
        return out
