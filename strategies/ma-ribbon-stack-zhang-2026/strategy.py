"""Bullish moving-average ribbon on S&P 500 stocks.

Paper: Zhang, H. (2026), "Testing the Premises Behind Popular Technical-Analysis
Scripts under Pre-Registration", arXiv:2612.02302.

Rules (meta.json "rules"):
1. On each trading day, take the adjusted daily closes of that day's S&P 500
   members.
2. For each stock, compute the simple moving averages of its last 5, 20 and 60
   closes, including the current close. Skip stocks that have fewer than 60
   valid closes in the window or that have no price on the decision date.
3. A stock qualifies when all three conditions hold: close > 5-day average,
   5-day average > 20-day average, and close > 60-day average.
4. Set the target weight of each qualifying stock to 1/N, where N is the number
   of qualifying stocks, so the portfolio is fully invested and long only. All
   other stocks get weight 0.
5. If no stock qualifies, hold all cash, which earns nothing.
6. Recompute the signal every session. Each position is effectively held for
   one session and kept only while the stock still qualifies at the next
   decision. Trades execute at the next session's close.

Implementation notes
* The "window" is the last 60 rows of ``prices`` (lookback = 60). A stock is
  used only if all 60 of its closes in that window are present, which also
  guarantees a price on the decision date. Before 60 rows are available no
  stock qualifies.
* All inequalities are strict. Weights are returned only for qualifying
  columns of today's ``prices``; every other stock (including names that left
  the index, which the engine sells) gets weight 0. No qualifying stock means
  an empty dict (all cash).
* The full target is re-sent every session, so qualifying holdings are
  re-balanced back to 1/N daily, as rule 4 states.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT = 5
MEDIUM = 20
LONG = 60


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = LONG

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG:
            return {}
        window = prices.iloc[-LONG:]
        valid = window.notna().all()

        close = window.iloc[-1]
        sma_short = window.iloc[-SHORT:].mean()
        sma_medium = window.iloc[-MEDIUM:].mean()
        sma_long = window.mean()

        qualifies = (
            valid
            & (close > sma_short)
            & (sma_short > sma_medium)
            & (close > sma_long)
        )
        picks = sorted(str(t) for t in qualifies.index[qualifies.to_numpy()])
        if not picks:
            return {}
        w = 1.0 / len(picks)
        return {t: w for t in picks}
