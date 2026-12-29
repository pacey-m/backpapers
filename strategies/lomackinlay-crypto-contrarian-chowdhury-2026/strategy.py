"""Weekly cross-sectional contrarian on large cryptocurrencies (weighted relative strength).

Paper: Chowdhury, S. S. H. and Sharmin, R. (2026), "Momentum and Contrarian
Returns in Cryptocurrency Investments", Journal of Accounting and Finance in
Emerging Economies 12(4), 903-918. doi:10.26710/jafee.v12i4.4193

Rules (meta.json "rules"):
1. Universe: BTC, ETH, USDT, BNB, USDC, XRP, ADA, DOGE, TRX, LTC, XLM, BCH, ETC,
   VET, FIL, LINK, XMR and THETA (all against USD). Decide once a week at the
   last session of the week, the Sunday close on the crypto calendar (our choice
   of weekday).
2. For each coin with a price both on the decision date and 7 sessions (calendar
   days) earlier, compute the one-week formation return as the natural log of
   today's close divided by the close 7 sessions earlier. Coins missing either
   price get zero weight. No day or week is skipped between formation and
   holding.
3. Let Q be the number of coins with a valid return, and the market return the
   simple equal-weighted average of those Q returns, stablecoins included.
4. Contrarian weights (the reverse of the paper's relative strength weights):
   each coin's raw weight is minus (1/Q) times (its return minus the market
   return). Coins below the average are bought and coins above it are sold
   short, larger gaps get larger weights, and the weights sum to zero.
5. Scale: with returns in decimal units, multiply every raw weight by the
   constant 10 (our choice). If the sum of absolute weights then exceeds 2,
   scale all weights down proportionally so that it equals 2. Do not otherwise
   normalise, so exposure grows with the cross-sectional spread of returns.
6. Hold these weights for one week, then replace them with the weights from the
   new formation week. There are no overlapping portfolios, filters or stops.
   Capital not used earns nothing.

Implementation notes
* "7 sessions earlier" is the eighth row from the end of the daily window, so
  lookback = 8. Prices are not forward-filled: a coin with a missing (or
  non-positive) price at either end is excluded and gets weight 0.
* With fewer than two valid coins, all weights are zero.
* The first position is taken at the first week end. The engine's forced initial
  decision, if it is not a week end, holds nothing.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_DAYS = 7
MULTIPLIER = 10.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD",
        "ETH-USD",
        "USDT-USD",
        "BNB-USD",
        "USDC-USD",
        "XRP-USD",
        "ADA-USD",
        "DOGE-USD",
        "TRX-USD",
        "LTC-USD",
        "XLM-USD",
        "BCH-USD",
        "ETC-USD",
        "VET-USD",
        "FIL-USD",
        "LINK-USD",
        "XMR-USD",
        "THETA-USD",
    ]
    rebalance = "W"
    lookback = FORMATION_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if not ctx.is_week_end or len(prices) <= FORMATION_DAYS:
            return flat

        now = prices.iloc[-1]
        before = prices.iloc[-1 - FORMATION_DAYS]
        valid = (now > 0.0) & (before > 0.0)
        returns = np.log(now[valid] / before[valid])

        count = len(returns)
        if count < 2:
            return flat

        raw = -(returns - returns.mean()) / count
        scaled = raw * MULTIPLIER
        gross = float(scaled.abs().sum())
        if gross > MAX_GROSS:
            scaled = scaled * (MAX_GROSS / gross)

        return {t: float(scaled.get(t, 0.0)) for t in self.universe}
