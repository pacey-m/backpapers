"""Short-term outperformance persistence in iShares country ETFs (long-short).

Paper: Rompotis, G. G. (2011), "Predictable patterns in ETFs' return and
tracking error", Studies in Economics and Finance. doi:10.1108/10867371111110534

Rules (meta.json "rules"):
1. Universe: the 18 iShares country ETFs listed in instruments.
2. At each month-end session, compute each ETF's total return over the previous
   21 sessions. Ranking by return over the S&P 500 gives the same order, so SPY
   is not needed.
3. Rank the 18 ETFs from highest to lowest return.
4. Go long the top 5 ETFs at +10% weight each and short the bottom 5 at -10%
   each. Gross exposure is 100%, net exposure is 0, and the remaining 8 ETFs get
   weight 0.
5. Rebalance monthly, with trades executed at the next session's close. Hold
   until the next month-end.

Implementation notes
* The 21-session return uses the last 22 closes: close[t] / close[t-21] - 1.
  Adjusted closes make it a total return.
* An ETF without a valid return on the date (missing or non-positive price) is
  dropped for that date. If fewer than 10 ETFs have a valid return, the
  portfolio holds nothing (the top 5 and bottom 5 would overlap). The engine
  normally guarantees full prices, so this is only a safeguard.
* Ties in return are broken deterministically by ticker (alphabetical).
* The engine's forced initial decision is not a month-end; the rule is applied
  there to the latest 22 closes all the same.
* lookback = 30 sessions comfortably contains the 22 closes needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 21
N_SIDE = 5
LEG_WEIGHT = 0.10


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWC", "EWA", "EWH", "EWS", "EWY", "EWT",
        "EWZ", "EWW", "EWP", "EWQ", "EWI", "EWL", "EWD", "EWM", "EWN",
    ]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < WINDOW + 1:
            return out

        last = prices.iloc[-1]
        first = prices.iloc[-(WINDOW + 1)]
        returns: list[tuple[str, float]] = []
        for t in self.universe:
            if t not in prices.columns:
                continue
            p1 = float(last[t])
            p0 = float(first[t])
            if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0.0 or p1 <= 0.0:
                continue
            returns.append((t, p1 / p0 - 1.0))

        if len(returns) < 2 * N_SIDE:
            return out

        ranked = sorted(returns, key=lambda x: (-x[1], x[0]))
        for t, _ in ranked[:N_SIDE]:
            out[t] = LEG_WEIGHT
        for t, _ in ranked[-N_SIDE:]:
            out[t] = -LEG_WEIGHT
        return out
