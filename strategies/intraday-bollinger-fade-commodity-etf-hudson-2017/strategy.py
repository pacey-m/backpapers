"""Intraday 15-minute Bollinger fade on gold, silver and oil ETFs.

Paper: Hudson, R. S., McGroarty, F. and Urquhart, A. (2017), "Sampling
frequency and the performance of different types of technical trading rules",
Finance Research Letters. doi:10.1016/j.frl.2016.12.015

Rules (meta.json "rules"):
1. Use 15-minute bars of GLD, SLV and USO over regular hours (09:30-16:00 ET).
   Decisions are made at the close of each 15-minute bar at 10:00, 10:15, ...,
   15:30 ET. Orders fill one minute later.
2. For each ETF at each decision time, compute the mean m and sample standard
   deviation s of the last 20 completed 15-minute bar closes, including the
   current bar. The bars may span the previous session, which is simpler.
   Require at least 20 bars. z = (close - m) / s.
3. Entry when flat: if z < -2, go long the ETF with weight +1/3. If z > +2, go
   short with weight -1/3. Each ETF is handled independently, so gross
   exposure is at most 1.
4. Exit: a long is closed (weight 0) when the close is at or above the current
   20-bar mean m. A short is closed when the close is at or below m. Otherwise
   the position is held (no change).
5. No new entries at or after the 15:45 decision. At the 'close-1' decision
   (15:59 ET), set all weights to 0, so no position is held overnight.
6. No stop-loss. Expected time in the market is a small fraction of the day,
   and the portfolio is mostly in cash.

Implementation notes
* Decision times are the bar ends 10:00 ... 15:45 plus "close-1". The 15:45
  decision exists only so that exits (rule 4) can still fire there; rule 5
  forbids entries at it. "close-1" (15:59, or 12:59 on early-close days) is
  recognised by its minute not being a multiple of 15; it closes everything.
  On early-close days, clock times after the close are skipped by the engine.
* The current position is read from ctx.holdings (its sign gives long/short).
* An ETF with fewer than 20 valid closes, or s == 0 (or non-finite), is left
  unchanged (no entry; an open position is kept until the flat-at-close rule).
* Signals use 15-minute bar closes only. Returns None when nothing changes.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 20
Z_ENTRY = 2.0
SLICE = 1.0 / 3.0
NO_ENTRY_FROM = (15, 45)  # (hour, minute) ET


def _bar_ends() -> list[str]:
    times = []
    for minutes in range(10 * 60, 15 * 60 + 46, 15):
        times.append(f"{minutes // 60:02d}:{minutes % 60:02d}")
    return times


class Strategy(BaseStrategy):
    universe = ["GLD", "SLV", "USO"]
    rebalance = "I"
    decision_times = _bar_ends() + ["close-1"]
    bar = "15Min"
    fields = ["close"]
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        t = ctx.time
        if t is None:
            return None

        # Flat-at-close decision ("close-1": 15:59, or 12:59 on early closes).
        if t.minute % 15 != 0:
            if not ctx.holdings:
                return None
            return {tk: 0.0 for tk in self.universe}

        entries_allowed = (t.hour, t.minute) < NO_ENTRY_FROM
        out: dict[str, float | None] = {}

        for tk in self.universe:
            if tk not in prices.columns:
                continue
            closes = prices[tk].dropna().iloc[-WINDOW:]
            if len(closes) < WINDOW:
                continue
            values = closes.to_numpy(dtype=float)
            m = float(np.mean(values))
            s = float(np.std(values, ddof=1))
            close = float(values[-1])
            held = float(ctx.holdings.get(tk, 0.0))

            if held > 0.0:
                if close >= m:
                    out[tk] = 0.0
            elif held < 0.0:
                if close <= m:
                    out[tk] = 0.0
            elif entries_allowed:
                if not math.isfinite(s) or s <= 0.0:
                    continue
                z = (close - m) / s
                if z < -Z_ENTRY:
                    out[tk] = SLICE
                elif z > Z_ENTRY:
                    out[tk] = -SLICE

        if not out:
            return None
        for tk in self.universe:
            if tk not in out and tk in ctx.holdings:
                out[tk] = None
        return out
