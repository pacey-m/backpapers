"""SOXL Opening Blitz (intraday proxy).

Paper: 韩英善 (2026), "FHAT Technical Note 090: SOXL 10-Second Opening Blitz,
MFR Divergence, and MUU Earnings Node-Pulse Orders", Zenodo.
doi:10.5281/zenodo.25385263

Rules (meta.json "rules"):
1. Use 5-minute bars of SOXL. Decisions are made at 09:35 and 10:00 US
   Eastern; each order fills one minute later.
2. At 09:35, if the first 5-minute bar (09:30-09:35) closed above its open,
   target weight +1.0 in SOXL; otherwise stay in cash (weight 0).
3. At 10:00, close any position (weight 0).
4. Never hold overnight. No shorting. Cash earns nothing.

Implementation notes
* Bars are indexed by their END time, so at the 09:35 decision the last
  completed bar is the one ending 09:35, which is the session's first bar
  (09:30-09:35). Its open and close come from ``fields = ["open", "close"]``.
* If that bar is missing (the last bar is not today's 09:35 bar) or its open
  or close is NaN, the strategy stays in cash at 09:35 (simplest reading).
* "Close above its open" is a strict inequality: an unchanged bar means cash.
* The 10:00 exit returns weight 0, so nothing is ever held overnight. Returning
  0 when already flat trades nothing and costs nothing.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SOXL"
ENTRY_WEIGHT = 1.0
FIRST_BAR_END_HOUR = 9
FIRST_BAR_END_MINUTE = 35


class Strategy(BaseStrategy):
    universe = ["SOXL"]
    rebalance = "I"
    decision_times = ["09:35", "10:00"]
    bar = "5Min"
    fields = ["open", "close"]
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        t = ctx.time
        is_entry_decision = (
            t is not None
            and t.hour == FIRST_BAR_END_HOUR
            and t.minute == FIRST_BAR_END_MINUTE
        )
        if not is_entry_decision or len(prices) == 0:
            # 10:00 decision (or anything else): be flat.
            return {TICKER: 0.0}

        last_end = prices.index[-1]
        is_first_bar = (
            last_end.date() == t.date()
            and last_end.hour == FIRST_BAR_END_HOUR
            and last_end.minute == FIRST_BAR_END_MINUTE
        )
        if not is_first_bar:
            return {TICKER: 0.0}

        bar_open = float(prices["open"][TICKER].iloc[-1])
        bar_close = float(prices["close"][TICKER].iloc[-1])
        if math.isnan(bar_open) or math.isnan(bar_close):
            return {TICKER: 0.0}

        return {TICKER: ENTRY_WEIGHT if bar_close > bar_open else 0.0}
