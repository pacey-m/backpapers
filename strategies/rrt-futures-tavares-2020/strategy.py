"""Reward-to-risk timing across futures markets.

Paper: Tavares, R. de S., Caldeira, J. F. and Raimundo Junior, G. de S. (2020),
"It's all in the timing again: simple active portfolio strategies that
outperform naive diversification in the cryptocurrency market", Applied
Economics Letters. doi:10.1080/13504851.2020.1859446

Rules (meta.json "rules"):
1. Universe: the 14 futures ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F,
   ZC=F, ZS=F, LE=F, 6E=F, 6J=F and 6A=F.
2. Decide on the last session of each month, using daily closes up to and
   including that session.
3. For each market, take the last 252 daily simple returns (close divided by the
   previous close, minus 1). A market is eligible only if at least 240 of those
   returns are available.
4. For each eligible market, compute the arithmetic mean of these returns (mu)
   and their sample variance (var, with n-1 in the denominator). No risk-free
   rate is subtracted, because futures returns are already excess returns.
5. Compute each market's score as max(mu, 0) / var. A market that is not
   eligible, or whose variance is zero or not finite, scores 0.
6. Set each market's target weight to its score divided by the sum of all
   scores, so the weights are non-negative and add up to 1 (100% of NAV in
   notional exposure, with no leverage and no per-market cap).
7. If every score is 0, hold no positions until the next month-end.
8. Weights are reset to the new targets at every month-end. There are no short
   positions, stops or trades between rebalances.

Implementation notes
* The last 253 rows of closes give the 252 returns. Returns are computed with no
  filling of missing closes; NaN and infinite returns are dropped per market
  before counting them and taking the mean and variance.
* All 14 tickers are returned at every rebalance, with 0 for those not held.
* The engine's one forced initial decision is not necessarily a month-end; the
  same rule applies there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_WINDOW = 252
MIN_RETURNS = 240


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F",
        "HG=F", "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F", "6A=F",
    ]
    rebalance = "M"
    lookback = RETURN_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices.iloc[-(RETURN_WINDOW + 1):]
        returns = (closes / closes.shift(1) - 1.0).iloc[1:]
        returns = returns.replace([np.inf, -np.inf], np.nan)

        scores: dict[str, float] = {}
        for ticker in self.universe:
            valid = returns[ticker].dropna()
            score = 0.0
            if len(valid) >= MIN_RETURNS:
                mu = float(valid.mean())
                var = float(valid.var(ddof=1))
                if math.isfinite(var) and var > 0.0:
                    score = max(mu, 0.0) / var
            scores[ticker] = score

        total = sum(scores.values())
        if total <= 0.0:
            return {ticker: 0.0 for ticker in self.universe}
        return {ticker: scores[ticker] / total for ticker in self.universe}
