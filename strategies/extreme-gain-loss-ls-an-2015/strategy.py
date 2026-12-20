"""Long-short on stocks with extreme unrealized gains or losses.

Paper: An, L. (2015), "Asset Pricing When Traders Sell Extreme Winners and
Losers", Review of Financial Studies. doi:10.1093/rfs/hhv060

Rules (meta.json "rules"):
1. At each month-end, for every S&P 500 member with at least 250 sessions of
   history, take the last 250 daily closes (the current close included).
2. Treat each past close s as a possible purchase price. The unrealized return
   for that holder is ln(P_t / P_s).
3. The score is the mean over the 250 past closes of the absolute value of that
   unrealized return. A high score means the holders' gains or losses are large
   in magnitude.
4. Rank stocks by score. Go long the top decile, equal-weighted, with a total
   of +1.0.
5. Go short the bottom decile, equal-weighted, with a total of -1.0.
6. Rebalance monthly. Weights are held until the next month-end.

Implementation notes
* The 250 closes include the current close (s = t), whose unrealized return is
  0. It is counted in the mean, as rule 1 says the window includes it.
* A stock is scored only if all 250 closes in the window are present and
  positive; stocks with any NaN in the window are dropped.
* Decile size is floor(n / 10), with a minimum of 1, where n is the number of
  scored stocks. Ties in score are broken by ticker (alphabetical) so the
  selection is deterministic.
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest close.
* Gross exposure is 2.0 (long +1.0, short -1.0), the engine's maximum.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
DECILE = 10
LONG_TOTAL = 1.0
SHORT_TOTAL = -1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW:
            return {}
        window = prices.iloc[-WINDOW:]
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] < 2:
            return {}

        logp = np.log(window)
        score = (logp.iloc[-1] - logp).abs().mean()
        score = score[np.isfinite(score)]
        n = len(score)
        if n < 2:
            return {}

        k = max(int(math.floor(n / DECILE)), 1)
        k = min(k, n // 2)
        table = pd.DataFrame({"ticker": score.index.astype(str), "score": score.to_numpy()})
        ranked = table.sort_values(["score", "ticker"], ascending=[False, True], kind="mergesort")
        longs = list(ranked["ticker"].iloc[:k])
        shorts = list(ranked["ticker"].iloc[-k:])

        out: dict[str, float] = {}
        for t in longs:
            out[t] = float(LONG_TOTAL / k)
        for t in shorts:
            out[t] = float(SHORT_TOTAL / k)
        return out
