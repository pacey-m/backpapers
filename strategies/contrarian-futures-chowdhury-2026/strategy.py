"""Weekly cross-sectional contrarian strategy on futures.

Paper: Chowdhury, S. S. H. and Sharmin, R. (2026), "Momentum and Contrarian
Returns in Cryptocurrency Investments", Journal of Accounting and Finance in
Emerging Economies 12(4), 903-918. doi:10.26710/jafee.v12i4.4193

Rules (meta.json "rules"):
1. The universe is 35 futures (front contracts): ES, NQ, YM, ZT, ZF, ZN, ZB,
   UB, CL, BZ, NG, RB, HO, GC, SI, HG, PL, PA, ZC, ZS, ZW, KE, ZM, ZL, LE, HE,
   GF, 6E, 6J, 6B, 6A, 6C, 6S, 6M and 6N (our choice of markets). On each
   decision date only markets with a price both on that date and on the previous
   week's last session take part; Q is their number.
2. On the last session of each week, compute each market's one-week formation
   return as the natural log of its close on that date divided by its close on
   the last session of the previous week.
3. Compute the market return as the equal-weighted average of the Q formation
   returns, and each market's relative return as its own formation return minus
   this average.
4. Take the contrarian side: each market's raw weight is minus (1/Q) times its
   relative return. Markets below the average are bought, markets above it are
   shorted, larger gaps get larger weights, and the raw weights sum to zero.
5. Multiply every raw weight by the same constant, 50 (our choice). If the sum
   of absolute weights then exceeds 2, scale all weights down proportionally so
   that it equals 2. There is no other normalisation or volatility scaling.
6. Hold the portfolio for one week, then replace it with the weights from the
   new formation week.

Implementation notes
* Weeks are calendar weeks (Monday to Sunday). The previous week's last session
  is the last row of ``prices`` before the decision date's week. Prices are not
  forward-filled: a market missing either price gets weight 0 and is left out of
  the average and of Q. A price that is not positive counts as missing, since
  its log return is undefined.
* If there is no previous week in the window, or fewer than 2 markets are valid,
  nothing is held.
* The engine's one forced initial decision may not be a week end; there the
  return runs from the previous week's last close to the decision date's close.
* Prices are back-adjusted daily settlements, so only price ratios are used.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MULTIPLIER = 50.0
MAX_GROSS = 2.0
MIN_MARKETS = 2


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F",
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F",
    ]
    rebalance = "W"
    lookback = 15

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weeks = prices.index.to_period("W")
        earlier = prices.loc[weeks < weeks[-1]]
        if earlier.empty:
            return {}

        close = prices.iloc[-1]
        previous = earlier.iloc[-1]
        valid = (close > 0.0) & (previous > 0.0)  # False for missing prices too
        count = int(valid.sum())
        if count < MIN_MARKETS:
            return {}

        formation = np.log(close[valid] / previous[valid])
        relative = formation - formation.mean()
        target = -MULTIPLIER * relative / count

        gross = float(target.abs().sum())
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross)

        return {ticker: float(weight) for ticker, weight in target.items()}
