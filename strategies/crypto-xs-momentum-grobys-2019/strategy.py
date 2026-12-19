"""Cross-sectional cryptocurrency momentum (weekly winners minus losers).

Paper: Grobys, K. and Sapkota, N. (2019), "Cryptocurrencies and momentum",
Economics Letters. doi:10.1016/j.econlet.2019.03.028

Rules (meta.json "rules"):
1. Decide on the last session of each week (crypto calendar, every UTC day is
   a session).
2. For each coin with at least 29 days of price history, compute the return
   over the past 28 days (close today / close 28 days ago - 1).
3. Rank coins by this return. Go long the top third (rounded down, at least 2
   coins) with equal weights summing to +0.5, and short the bottom third with
   equal weights summing to -0.5.
4. Other coins get weight 0. Gross exposure is 1.0. Hold until the next weekly
   rebalance.

Implementation notes
* rebalance = "W": on the crypto calendar the week ends on Sunday. The engine's
  one forced first decision is usually not a Sunday; the same rule is applied.
* "28 days ago" is the row 28 sessions before the decision date's row
  (prices.iloc[-29]); crypto sessions are calendar days. A coin is eligible
  only if both closes are finite and positive.
* Basket size per side is max(2, floor(n_eligible / 3)). Following the
  extraction step's note, if fewer than 6 coins are eligible the strategy holds
  nothing (with all 17 coins priced this never binds).
* Ties in the 28-day return are broken deterministically by ticker name
  (alphabetical order goes first in each sort).
* Longs get +0.5 / n_long each, shorts -0.5 / n_short each: dollar neutral,
  gross exposure 1.0.
* lookback = 35 days (29 rows are needed).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_DAYS = 28
MIN_ELIGIBLE = 6
MIN_PER_SIDE = 2
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD", "ADA-USD",
        "XLM-USD", "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD",
        "NEO-USD", "ZEC-USD", "DOGE-USD", "BNB-USD", "LINK-USD",
    ]
    rebalance = "W"
    lookback = 35

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < LOOKBACK_DAYS + 1:
            return out

        today = prices.iloc[-1]
        past = prices.iloc[-(LOOKBACK_DAYS + 1)]
        rets: list[tuple[float, str]] = []
        for t in self.universe:
            if t not in prices.columns:
                continue
            p1, p0 = float(today[t]), float(past[t])
            if math.isfinite(p1) and math.isfinite(p0) and p1 > 0.0 and p0 > 0.0:
                rets.append((p1 / p0 - 1.0, t))

        n = len(rets)
        if n < MIN_ELIGIBLE:
            return out
        k = max(MIN_PER_SIDE, n // 3)

        winners = sorted(rets, key=lambda x: (-x[0], x[1]))[:k]
        losers = sorted(rets, key=lambda x: (x[0], x[1]))[:k]
        for _, t in winners:
            out[t] = SIDE_GROSS / k
        for _, t in losers:
            out[t] = -SIDE_GROSS / k
        return out
