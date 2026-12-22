"""10% filter rule on Bitcoin and Ether (long/short).

Paper: Lekovic, M. (2018), "Evidence for and Against the Validity of Efficient
Market Hypothesis", Economic Themes 56(3), 369-387. doi:10.2478/ethemes-2018-0022

Rules (meta.json "rules"):
1. Run the rule separately on BTC-USD and ETH-USD using daily closes; each coin
   gets a 50% capital slice (target weight +0.5, -0.5 or 0).
2. State per coin: direction (flat, long or short), a running trough and a
   running peak. Warm-up: initialise the trough and peak to the first close in
   the history window, state flat.
3. Each day, update: if the state is not short, peak = max(peak, close); if the
   state is not long, trough = min(trough, close). While flat, track both.
4. If flat or short and close >= trough * 1.10: go long and reset the peak to
   the current close.
5. If flat or long and close <= peak * 0.90: go short and reset the trough to
   the current close.
6. While long, update the peak as the highest close since entry; while short,
   update the trough as the lowest close since entry; the opposite 10% move
   flips the position. If both triggers fire the same day (not possible after
   warm-up), keep the prior state.
7. Hold the position unchanged on days without a signal. The weight is +0.5
   long, -0.5 short per coin. Gross exposure is at most 1.

Implementation notes
* The state path is recomputed on every call from the first row of the
  700-day window (deterministic, no state kept between calls). Each coin starts
  at its own first non-NaN close in the window.
* Crypto runs on the 24/7 calendar, so the window is 700 calendar days.
  ETH-USD data starts 2017-11-09, so the backtest start is delayed until the
  window is full (engine "late start").
* Signals use daily closes only. If the recomputed state has the same sign as
  the current holding, that coin is kept untouched (None): positions drift with
  price and are only traded on a flip (or a move to/from flat).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

THRESHOLD = 0.10
SLICE = 0.5


def _filter_state(closes: np.ndarray) -> int:
    """Return the final direction (+1 long, -1 short, 0 flat) of the filter rule."""
    if closes.size == 0:
        return 0
    peak = float(closes[0])
    trough = float(closes[0])
    state = 0
    for c in closes:
        c = float(c)
        if state != -1:
            peak = max(peak, c)
        if state != 1:
            trough = min(trough, c)
        long_trig = state != 1 and c >= trough * (1.0 + THRESHOLD)
        short_trig = state != -1 and c <= peak * (1.0 - THRESHOLD)
        if long_trig and short_trig:
            continue
        if long_trig:
            state = 1
            peak = c
        elif short_trig:
            state = -1
            trough = c
    return state


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            closes = prices[t].dropna().to_numpy(dtype=float)
            state = _filter_state(closes)
            held = float(ctx.holdings.get(t, 0.0))
            held_sign = 1 if held > 0 else (-1 if held < 0 else 0)
            if state == held_sign:
                out[t] = None
            else:
                out[t] = float(state * SLICE)
                changed = True
        return out if changed else None
