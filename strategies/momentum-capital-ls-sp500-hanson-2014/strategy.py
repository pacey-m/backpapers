"""Cross-sectional momentum long-short on S&P 500 stocks.

Paper: Hanson, S. and Sunderam, A. (2014), "The Growth and Limits of Arbitrage:
Evidence from Short Interest", Review of Financial Studies 27(4), 1238-1286.
doi:10.1093/rfs/hht066

Rules (meta.json "rules"):
1. Decision date: last trading session of each month; universe = S&P 500
   members on that date.
2. For each stock with enough history, compute the return from the close about
   252 sessions ago to the close about 21 sessions ago (12-1 month momentum,
   skipping the most recent month).
3. Rank stocks by this return. Go long the top 20% (equal weight, total long
   weight 1.0) and short the bottom 20% (equal weight, total short weight -1.0).
4. Gross exposure is 2.0 and net exposure is about 0. Hold until the next
   month-end, then re-rank and rebalance fully.
5. Skip stocks with missing prices in the window.

Implementation notes
* Offsets count sessions back from the decision date t (the last row of
  ``prices``): momentum = close[t-21] / close[t-252] - 1, so 253 rows are
  needed. lookback = 260.
* "Missing prices in the window" is read as: a stock is eligible only if it has
  a positive, non-NaN close on every one of the last 253 sessions (t-252 to t).
* Each leg holds floor(20% of the eligible count) names, with a minimum of 10
  per leg; with fewer, hold nothing (return {}).
* Ties in momentum are broken by ticker (alphabetical) so results are
  deterministic.
* Weights are scaled by (1 - 1e-12) so floating-point rounding can never push
  gross exposure above the 2.0 cap; the effect is negligible.
* The engine's forced first decision is not a month-end; the same rule is
  applied on that date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_OFFSET = 252
SKIP_OFFSET = 21
LEG_FRACTION = 0.20
MIN_LEG = 10
SAFETY = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rows = LONG_OFFSET + 1
        if len(prices) < rows:
            return {}
        window = prices.iloc[-rows:]
        valid = window.notna().all() & (window > 0).all()
        cols = [c for c in window.columns if bool(valid[c])]
        if not cols:
            return {}

        start = window.iloc[0][cols].astype(float)
        end = window.iloc[-1 - SKIP_OFFSET][cols].astype(float)
        mom = end / start - 1.0
        mom = mom[np.isfinite(mom.to_numpy())]

        n = math.floor(LEG_FRACTION * len(mom))
        if n < MIN_LEG:
            return {}

        table = pd.DataFrame({"ticker": [str(t) for t in mom.index], "mom": mom.to_numpy()})
        longs = table.sort_values(["mom", "ticker"], ascending=[False, True]).iloc[:n]["ticker"]
        shorts = table.sort_values(["mom", "ticker"], ascending=[True, True]).iloc[:n]["ticker"]

        w = SAFETY / n
        out: dict[str, float] = {t: float(w) for t in longs}
        for t in shorts:
            out[t] = float(-w)
        return out
