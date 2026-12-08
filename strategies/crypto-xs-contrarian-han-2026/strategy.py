"""Daily cross-sectional crypto contrarian (quintile long-short).

Paper: Han, W. and Qu, L. (2026), "Sparse Autoencoders as Implicit
Diversification Regularisers for Cross-Sectional Cryptocurrency Returns",
Proceedings of the 7th ACM International Conference on AI in Finance
(ICAIF '26). doi:10.1145/3858063.3858690. The naive contrarian baseline.

Rules (meta.json "rules"):
1. The universe is the 17 crypto pairs listed. On each daily decision date t
   (UTC calendar day), use only coins with a valid close on both t and t-1.
2. For each eligible coin, compute the one-day log return
   ln(close_t / close_{t-1}).
3. Rank the eligible coins by this return. Let
   n = max(1, floor(0.2 * number of eligible coins)); with all 17 coins
   eligible, n = 3.
4. Go long the n coins with the lowest return, each with weight +1/n, so the
   long leg has gross 1.
5. Go short the n coins with the highest return, each with weight -1/n, so the
   short leg has gross 1. Net exposure is 0 and gross exposure is 2.
6. All other coins get weight 0. Rebalance fully every day; the engine
   executes at the next session's close.
7. If fewer than 2 coins are eligible, hold no positions.

Implementation notes
* A close is "valid" if it is finite and strictly positive (a log return needs
  both). Coins without a valid close on t or t-1 are left out and get 0.
* Coins are put in one ordering by (log return, position in ``universe``):
  the first n are the long leg and the last n the short leg, so ties are
  broken deterministically by ticker order and the legs never overlap.
* n is also capped at floor(eligible / 2), as the extraction notes ask; with
  at least 2 eligible coins the quintile rule never exceeds that cap, so the
  cap is only a safeguard.
* The full weight vector is returned every day (rule 6: full daily rebalance).
* lookback = 5 days; only the last two rows are used.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

QUANTILE = 0.2
MIN_ELIGIBLE = 2

UNIVERSE = [
    "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD", "ADA-USD",
    "XLM-USD", "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD",
    "NEO-USD", "ZEC-USD", "DOGE-USD", "BNB-USD", "LINK-USD",
]


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < 2:
            return out

        today = prices.iloc[-1]
        prev = prices.iloc[-2]
        ranked: list[tuple[float, int, str]] = []
        for i, t in enumerate(self.universe):
            if t not in prices.columns:
                continue
            c1, c0 = float(today[t]), float(prev[t])
            if not (math.isfinite(c1) and math.isfinite(c0)) or c1 <= 0.0 or c0 <= 0.0:
                continue
            ranked.append((math.log(c1 / c0), i, t))

        m = len(ranked)
        if m < MIN_ELIGIBLE:
            return out

        n = max(1, math.floor(QUANTILE * m))
        n = min(n, m // 2)
        ranked.sort(key=lambda x: (x[0], x[1]))

        for _, _, t in ranked[:n]:
            out[t] = 1.0 / n
        for _, _, t in ranked[-n:]:
            out[t] = -1.0 / n
        return out
