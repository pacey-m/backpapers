"""Intraday liquidity-sweep reversal on G10 FX pairs (15-minute bars).

Source: Caldin, A. S. (2026), "LAB #5481 NEUTRAL: TG AUTO: CHAMPION PIPELINE v2
#5480: FAILS_BENCH ... E8 Intelligence Research", Zenodo.
doi:10.5281/zenodo.24360654

Rules (meta.json "rules"):
1. Use 15-minute bars for EUR_USD, GBP_USD, NZD_USD and USD_JPY. Decide at the
   close of every 15-minute bar from 02:00 to 16:45 New York time, with orders
   filling one minute later.
2. Reference range: highest high and lowest low of the previous 48 bars
   (12 hours), excluding the current bar.
3. Short signal (sweep of the high): the just-completed bar's high is above the
   reference high and its close is back below the reference high. Long signal
   (sweep of the low): the bar's low is below the reference low and its close
   is back above the reference low.
4. Only open a new position in a pair when it is flat. Each position has weight
   +/-0.25 of NAV, so at most four positions and gross exposure of at most 1.
5. Record the sweep extreme (the bar's high for a short, its low for a long).
   Exit when the close at a decision time is beyond the sweep extreme (stop),
   when the position has gained 2 times its initial risk (distance from entry
   to the sweep extreme) at a decision time (target), or after 8 bars (2 hours)
   held.
6. Close all positions at the 16:45 decision. No overnight holding. Ignore
   signals when the reference range is below 5 bps of price.

Implementation notes
* Decision times are the 15-minute bar ends "02:00", "02:15", ..., "16:45"; the
  bar ending at the decision time is the latest row of ``prices`` (the
  "just-completed bar"). Fields high, low and close are used.
* No state is kept: the sweep extreme is recovered from history as the high
  (short) or low (long) of the signal bar, i.e. the last bar ending at or
  before ``ctx.entry_date`` (the fill one minute after the decision). Initial
  risk is measured from ``ctx.entry_price`` (the fill price) to that extreme.
* Stop and target are close-based, checked only at decision times. If the
  fill was already beyond the extreme (risk <= 0), the target is not used and
  the position exits on the stop or the 8-bar limit.
* The 8-bar limit counts bars completed since entry (as ``ctx.sessions_held``),
  so a position filled at 02:01 exits at the 04:00 decision.
* Exits take precedence: a pair that is held is never re-entered at the same
  decision. No new entries are opened at 16:45, where everything is closed.
* The reference window may span the previous session or the weekend gap; a
  signal needs 48 prior bars plus the current one, all priced. A bar that
  sweeps both the high and the low (both signals true) is ignored.
* Returns None when nothing changes, and None for held pairs that are kept.
* Speed: lookback is the minimum needed (49 bars: 48 reference bars plus the
  current one; a held position is at most 8 bars old, so its signal bar is
  always inside the window). The frame is converted to numpy once per call and
  everything else works on plain arrays.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

REF_BARS = 48
WEIGHT = 0.25
TARGET_R = 2.0
MAX_BARS_HELD = 8
MIN_RANGE = 0.0005  # 5 bps of price
TICKERS = ["EUR_USD", "GBP_USD", "NZD_USD", "USD_JPY"]
DECISION_TIMES = [f"{h:02d}:{m:02d}" for h in range(2, 17) for m in (0, 15, 30, 45)]
N_WIN = REF_BARS + 1
FIELD_KEYS = (
    [("high", t) for t in TICKERS]
    + [("low", t) for t in TICKERS]
    + [("close", t) for t in TICKERS]
)


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "15Min"
    fields = ["high", "low", "close"]
    lookback = N_WIN

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        held = {t: w for t, w in ctx.holdings.items() if t in TICKERS and w != 0}

        t_now = ctx.time
        if t_now is not None and t_now.hour == 16 and t_now.minute == 45:
            return {t: 0.0 for t in held} if held else None

        n_rows = len(prices)
        if n_rows == 0:
            return None
        win = min(n_rows, N_WIN)
        pos = prices.columns.get_indexer(pd.Index(FIELD_KEYS, tupleize_cols=False))
        if (pos < 0).any():
            return None
        arr = prices.to_numpy(dtype=float)[-win:][:, pos]
        n = len(TICKERS)
        h, l, c = arr[:, :n], arr[:, n:2 * n], arr[:, 2 * n:]
        idx = prices.index[-win:]

        out: dict[str, float | None] = {}
        changed = False
        for k, t in enumerate(TICKERS):
            if t not in held:
                continue
            if _should_exit(t, held[t], h[:, k], l[:, k], c[:, k], idx, ctx):
                out[t] = 0.0
                changed = True
            else:
                out[t] = None

        if win == N_WIN and len(held) < n:
            sides = _signals(h, l, c)
            for k, t in enumerate(TICKERS):
                if t in held or sides[k] == 0:
                    continue
                out[t] = float(sides[k]) * WEIGHT
                changed = True
        return out if changed else None


def _should_exit(t: str, w: float, h: np.ndarray, l: np.ndarray, c: np.ndarray,
                 idx: pd.DatetimeIndex, ctx: Context) -> bool:
    entered = ctx.entry_date.get(t)
    if entered is None:
        return False
    after = int(idx.searchsorted(entered, side="right"))
    if len(idx) - after >= MAX_BARS_HELD:
        return True
    entry = ctx.entry_price.get(t)
    sig_pos = after - 1
    if entry is None or sig_pos < 0:
        return False
    close = float(c[-1])
    is_long = w > 0
    extreme = float(l[sig_pos]) if is_long else float(h[sig_pos])
    if np.isnan(close) or np.isnan(extreme):
        return False
    if (is_long and close < extreme) or (not is_long and close > extreme):
        return True
    risk = (entry - extreme) if is_long else (extreme - entry)
    gain = (close - entry) if is_long else (entry - close)
    return risk > 0 and gain >= TARGET_R * risk


def _signals(h: np.ndarray, l: np.ndarray, c: np.ndarray) -> list[int]:
    ok = ~(np.isnan(h).any(axis=0) | np.isnan(l).any(axis=0) | np.isnan(c).any(axis=0))
    ref_high = h[:-1].max(axis=0)
    ref_low = l[:-1].min(axis=0)
    close = c[-1]
    pos_close = close > 0
    safe_close = np.where(pos_close, close, 1.0)
    wide = pos_close & ((ref_high - ref_low) / safe_close >= MIN_RANGE)
    short = (h[-1] > ref_high) & (close < ref_high)
    long = (l[-1] < ref_low) & (close > ref_low)
    valid = ok & wide
    side = np.where(valid & short & ~long, -1, np.where(valid & long & ~short, 1, 0))
    return [int(s) for s in side]
