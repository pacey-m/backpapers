"""Levy relative strength (price / 27-week average) long-short on the S&P 500.

Paper: Lekovic, M. (2018), "Evidence for and Against the Validity of Efficient
Market Hypothesis", Economic Themes 56(3), 369-387. doi:10.2478/ethemes-2018-0022
(rule taken from the paper's description of Levy, 1967).

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date, using the adjusted
   daily closes of those members.
2. Decision on the last session of each week. A week is 5 sessions, so the
   27-week average uses the last 135 daily closes up to and including the
   decision date.
3. For each stock, compute relative strength RS = today's close divided by the
   simple average of the last 135 daily closes (today included). Skip stocks
   with fewer than 135 valid closes.
4. Rank all eligible stocks by RS. Go long the top 10% (highest RS) with equal
   weights summing to +0.5, and short the bottom 10% (lowest RS) with equal
   weights summing to -0.5. Gross exposure is 1.0 and the net is about 0.
5. Every week, rebuild the target weights from scratch. Stocks that drop out of
   either decile are closed, and stocks that leave the index are closed.
6. No stop-loss and no leverage. Any capital not allocated stays in cash.

Implementation notes
* lookback = 135 sessions, so a stock is eligible only if all 135 closes in the
  window are valid (non-NaN) and their average is positive.
* Each leg holds int(round(0.1 * N)) names (at least 1), N = eligible stocks.
  If fewer than 50 stocks are eligible the portfolio holds cash (extraction
  step's guard; it does not bind with a normal S&P 500 window).
* Ties in RS are broken deterministically by ticker (alphabetical first).
* Returning a full dict every week closes anything not in it, including stocks
  that left the index. The forced first decision is not a week-end; the same
  rule is applied there with the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 135
DECILE = 0.10
LEG_GROSS = 0.5
MIN_ELIGIBLE = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-WINDOW:]
        if len(window) < WINDOW:
            return {}
        valid = window.notna().sum() >= WINDOW
        cols = valid[valid].index
        if len(cols) == 0:
            return {}
        sub = window[cols]
        avg = sub.mean()
        rs = (sub.iloc[-1] / avg).where(avg > 0)
        rs = rs.replace([np.inf, -np.inf], np.nan).dropna()
        rs = rs.sort_index()
        n = len(rs)
        if n < MIN_ELIGIBLE:
            return {}
        k = max(1, int(round(DECILE * n)))
        top = rs.sort_values(ascending=False, kind="mergesort").index[:k]
        bottom = rs.sort_values(ascending=True, kind="mergesort").index[:k]
        out: dict[str, float] = {}
        for t in bottom:
            out[str(t)] = -LEG_GROSS / k
        for t in top:
            out[str(t)] = LEG_GROSS / k
        return out
