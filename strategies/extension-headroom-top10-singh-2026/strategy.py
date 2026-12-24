"""Extension Headroom Top-10 Weekly Stock Selection.

Paper: Singh, S. (2026), "Boolean Confluence versus Continuous Feasibility
Scoring: An Out-of-Sample Ablation of Multi-Horizon Trade-Selection Signals in
Liquid U.S. Equities", SSRN. doi:10.2139/ssrn.7815360

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). Decide on
   the last session of each week.
2. For each stock compute SMA50 and SMA200 of daily adjusted closes, and the
   standard deviation of daily log returns over the last 60 sessions (vol60).
3. Extension = ln(close / SMA50) / (vol60 * sqrt(50)). Lower means more headroom.
4. Eligible stocks: close > SMA200 and full history available (at least 200
   sessions).
5. Rank eligible stocks by Extension ascending (lowest first) and select the
   10 lowest.
6. Target weights: 10% each in the selected stocks, 0 elsewhere (the rest is
   cash). Fewer than 10 eligible: 10% each in those available.
7. Hold until the next weekly rebalance, where the selection is recomputed;
   trades execute at the next session's close.

Implementation notes
* Only the columns of ``prices`` (that day's members) are considered. A stock
  is skipped if any of its last 200 closes is missing or not positive ("full
  history available").
* vol60 is the sample standard deviation (ddof=1) of the 60 daily log returns
  computed from the last 61 closes. A stock with zero or non-finite vol60 has no
  defined Extension and is skipped.
* Ties in Extension are broken by ticker (alphabetical).
* The forced first decision is not a week-end; the same rule is applied there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_FAST = 50
SMA_SLOW = 200
VOL_WINDOW = 60
TOP_N = 10
WEIGHT = 0.10


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 250

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < SMA_SLOW:
            return {}
        window = prices.iloc[-SMA_SLOW:]
        valid = window.notna().all() & (window > 0).all()
        closes = window.loc[:, valid]
        if closes.shape[1] == 0:
            return {}

        close = closes.iloc[-1]
        sma200 = closes.mean()
        sma50 = closes.iloc[-SMA_FAST:].mean()
        log_ret = np.log(closes.iloc[-(VOL_WINDOW + 1):]).diff().iloc[1:]
        vol60 = log_ret.std(ddof=1)

        extension = np.log(close / sma50) / (vol60 * math.sqrt(SMA_FAST))
        eligible = (close > sma200) & (vol60 > 0) & np.isfinite(extension)
        ext = extension[eligible]
        if ext.empty:
            return {}

        ranked = pd.DataFrame({"ext": ext.astype(float), "ticker": ext.index})
        ranked = ranked.sort_values(["ext", "ticker"], kind="mergesort")
        selected = ranked["ticker"].iloc[:TOP_N]
        return {str(t): WEIGHT for t in selected}
