"""Opening Range Width Regime Model (QQQ proxy).

Paper: Albañez, M. (2026), "The Opening Range Regime Model", SSRN working
paper. doi:10.2139/ssrn.7799218

Rules (meta.json "rules"):
1. Use 30-minute bars on QQQ, regular hours only. Decisions are at 10:00 ET
   (fills one minute later) and at close-1 (exit).
2. At 10:00 on each session, compute the opening range width
   W = (high of 9:30-10:00 minus low of 9:30-10:00) / close at 10:00, as a
   fraction of price.
3. Compute the percentile rank of today's W within the previous 250 sessions'
   W values (no look-ahead). Skip trading until 250 prior values exist.
4. Assign one of nine regimes by percentile: regime k covers the percentile
   range [(k-1)/9, k/9) for k=1..9.
5. Opening direction d = sign(close at 10:00 minus open at 9:30). If d is 0,
   stay flat.
6. Regimes 1-3 (narrowest): trade with the opening direction, weight = d * 1.0.
7. Regimes 4-6 (middle): stay flat.
8. Regimes 7-9 (widest): fade the opening direction, weight = -d * 1.0.
9. Exit any open position at the close-1 decision (weight 0), so the strategy
   is flat overnight.
10. No stops or targets. A single position, at most 1.0 gross.

Implementation notes
* The 9:30-10:00 range is the first 30-minute bar of the session (the bar
  whose END time is 10:00); its open is the 9:30 open, its close the 10:00
  close. At the 10:00 decision that bar is the last row of ``prices``.
* Past widths come from the 10:00 bars of earlier sessions in the window;
  a session whose 10:00 bar is missing (e.g. cut off at the window start) is
  left out. lookback = 3500 bars (about 265 sessions) holds 250+ prior values.
* Percentile rank = fraction of the previous 250 widths strictly below
  today's width; regime = min(8, floor(rank * 9)) + 1.
* If today's 10:00 bar is missing or has NaN/non-positive values, stay flat.
* Half-day sessions are not skipped: the rules do not mention them, the 10:00
  bar exists on them and close-1 exits before the early close. (The
  extraction note suggested skipping them; the rules take precedence.)
* When nothing changes (already flat), return None so nothing is traded.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
HISTORY = 250
N_REGIMES = 9
SIZE = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = ["10:00", "close-1"]
    bar = "30Min"
    fields = ["open", "high", "low", "close"]
    lookback = 3500

    def _flat(self, ctx: Context) -> dict[str, float] | None:
        return {} if ctx.holdings else None

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = ctx.time
        if t is None or not (t.hour == 10 and t.minute == 0):
            # close-1 (or any other decision): be flat overnight.
            return self._flat(ctx)
        if len(prices) == 0:
            return self._flat(ctx)

        idx = prices.index
        first_bar = (idx.hour == 10) & (idx.minute == 0)
        last = idx[-1]
        same_day = (last.year, last.month, last.day) == (t.year, t.month, t.day)
        if not (same_day and first_bar[-1]):
            return self._flat(ctx)

        o = prices["open"][TICKER][first_bar]
        h = prices["high"][TICKER][first_bar]
        lo = prices["low"][TICKER][first_bar]
        c = prices["close"][TICKER][first_bar]
        width = ((h - lo) / c).to_numpy(dtype=float)

        today_w = width[-1]
        today_o = float(o.iloc[-1])
        today_c = float(c.iloc[-1])
        if not (math.isfinite(today_w) and math.isfinite(today_o)
                and math.isfinite(today_c) and today_c > 0.0):
            return self._flat(ctx)

        past = width[:-1]
        past = past[np.isfinite(past)]
        if len(past) < HISTORY:
            return self._flat(ctx)
        past = past[-HISTORY:]

        rank = float((past < today_w).sum()) / HISTORY
        regime = min(N_REGIMES - 1, int(math.floor(rank * N_REGIMES))) + 1

        diff = today_c - today_o
        d = 1.0 if diff > 0 else (-1.0 if diff < 0 else 0.0)
        if d == 0.0 or 4 <= regime <= 6:
            return self._flat(ctx)
        w = d * SIZE if regime <= 3 else -d * SIZE
        return {TICKER: float(w)}
