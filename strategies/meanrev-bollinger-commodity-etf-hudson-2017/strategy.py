"""Bollinger mean-reversion on commodity ETFs.

Paper: Hudson, R. S., McGroarty, F. and Urquhart, A. (2017), "Sampling frequency
and the performance of different types of technical trading rules", Finance
Research Letters. doi:10.1016/j.frl.2016.12.015

Rules (meta.json "rules"):
1. Universe: GLD, SLV, USO, UNG, DBA, DBB. Decide each session close (daily
   rebalance). Each ETF is handled independently with a slot of 1/6 of NAV, so
   gross exposure is at most 1.
2. For each ETF compute the 20-session simple moving average and the 20-session
   sample standard deviation of closes (including today).
   Let z = (close - SMA) / std.
3. Flat to long entry: if z < -2, go long with weight +1/6. Flat to short entry:
   if z > +2, go short with weight -1/6.
4. Exit a long when z >= 0. Exit a short when z <= 0. Between signals, keep the
   current position (no change).
5. Also exit any position that has been held for 10 sessions without reaching
   its exit condition (time stop).
6. Unallocated capital stays in cash earning nothing.

Implementation notes
* The current position (long, short or flat) is read from ctx.holdings; the
  holding period comes from ctx.sessions_held, counted from the session the
  position was opened. The time stop fires once it reaches 10 sessions.
* Signals use daily closes only. All exits are decided at the close.
* An ETF that exits on a given day is not re-entered that same day; an entry
  can happen from the next decision onward if the condition still holds.
  Entries happen only from flat, so a long is never flipped straight to a short.
* Standard deviation is the sample one (ddof=1). An ETF with fewer than 20
  valid closes, or a zero or non-finite std, gets no new signal. If it is held,
  only the time stop applies to it.
* Tickers with no entry or exit get None (kept as they are). If nothing changes
  for any ticker, the method returns None.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 20
Z_ENTRY = 2.0
MAX_HOLD = 10
SLOT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["GLD", "SLV", "USO", "UNG", "DBA", "DBB"]
    rebalance = "D"
    lookback = 30

    def _zscore(self, series: pd.Series) -> float | None:
        closes = series.dropna()
        if len(closes) < WINDOW or pd.isna(series.iloc[-1]):
            return None
        window = closes.iloc[-WINDOW:]
        std = float(window.std(ddof=1))
        if not math.isfinite(std) or std <= 0.0:
            return None
        z = (float(window.iloc[-1]) - float(window.mean())) / std
        return z if math.isfinite(z) else None

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            z = self._zscore(prices[t]) if t in prices.columns else None
            held = float(ctx.holdings.get(t, 0.0))
            target: float | None = None
            if held > 0.0:
                if ctx.sessions_held(t, prices) >= MAX_HOLD or (z is not None and z >= 0.0):
                    target = 0.0
            elif held < 0.0:
                if ctx.sessions_held(t, prices) >= MAX_HOLD or (z is not None and z <= 0.0):
                    target = 0.0
            elif z is not None:
                if z < -Z_ENTRY:
                    target = SLOT
                elif z > Z_ENTRY:
                    target = -SLOT
            if target is not None:
                changed = True
            out[t] = target
        return out if changed else None
