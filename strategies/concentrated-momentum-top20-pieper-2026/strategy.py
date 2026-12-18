"""Concentrated top-20 momentum with extreme-winner tilt.

Paper: Pieper, D. A. (2026), "Riding the Amplifier: Concentrated Momentum in
the Market's New Amplifier Regime", SSRN working paper. doi:10.2139/ssrn.7691199

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using adjusted daily closes.
2. At each month-end, compute each stock's return from the close 252 sessions
   ago to the close 21 sessions ago (12-1 month momentum). Skip stocks with
   missing prices in that window.
3. Rank by that return and select the top 20 stocks.
4. Hold the 20 stocks at equal weight of 5% each (gross exposure 100%, fully
   invested, no shorts).
5. Rebalance monthly to the new top 20; stocks no longer in the list are sold.

Implementation notes
* Offsets are counted in sessions from the decision date t (the last row of
  ``prices``): "252 sessions ago" is row -253 and "21 sessions ago" is row -22.
  The lookback of 260 sessions covers this window.
* A stock qualifies only if it has a valid, positive close on every session from
  t-252 to t-21 inclusive (the full formation window). The others are skipped.
* Ties in momentum are broken by ticker, alphabetically, so the result is
  deterministic.
* If fewer than 20 stocks qualify, each qualifying stock still gets 5% and the
  rest stays in cash (extraction-step note). The weight is never scaled up.
* Rebalancing returns the full target portfolio, so any stock that drops out of
  the top 20 gets weight 0 and is sold.
* The engine's forced first decision is not a month-end. The same rule is
  applied there using the latest close as t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

START_OFFSET = 252   # sessions before t at which the formation window starts
SKIP_OFFSET = 21     # sessions before t at which the formation window ends
TOP_N = 20
WEIGHT = 0.05


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < START_OFFSET + 1:
            return {}
        window = prices.iloc[-(START_OFFSET + 1): -SKIP_OFFSET]
        valid = window.notna().all() & (window > 0).all()
        if not valid.any():
            return {}
        start = window.iloc[0][valid].astype(float)
        end = window.iloc[-1][valid].astype(float)
        momentum = (end / start - 1.0)
        momentum = momentum[np.isfinite(momentum.to_numpy())]
        if momentum.empty:
            return {}
        ranked = pd.DataFrame({"ticker": momentum.index.astype(str), "mom": momentum.to_numpy()})
        ranked = ranked.sort_values(["mom", "ticker"], ascending=[False, True], kind="mergesort")
        picks = ranked["ticker"].iloc[:TOP_N].tolist()
        return {t: WEIGHT for t in picks}
