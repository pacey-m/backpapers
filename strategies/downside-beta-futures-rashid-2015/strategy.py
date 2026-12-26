"""Downside beta long-short across futures markets.

Paper: Rashid, A. and Hamid, F. (2015), "Downside risk analysis of returns on
the Karachi Stock Exchange", Managerial Finance. doi:10.1108/mf-09-2014-0245
(The paper studies Karachi stocks; applying downside beta to futures is an
extension, see meta.json "replication".)

Rules (meta.json "rules"):
1. On the last session of each month, take for each of the 18 futures its daily
   simple returns (close over previous close, minus 1) for the most recent 252
   sessions up to and including that date. ES=F returns are the market return.
2. For each future, use only the sessions in that window where both its return
   and the ES=F return exist. A future is eligible only if it has at least 200
   such sessions.
3. For each eligible future, compute the mean of the market return (mu_m) and of
   the future's return (mu_i) over those sessions.
4. Let d = min(market return - mu_m, 0) on each session. The downside beta is
   the sum of (future return - mu_i) * d divided by the sum of d squared. This
   is the Harlow-Rao downside beta with the market's mean return as the
   threshold. ES=F is ranked like any other market.
5. Rank the eligible futures by downside beta. Let n be the number eligible and
   k = floor(n / 3), which is 6 when all 18 are eligible.
6. Give each of the k futures with the highest downside beta a weight of
   +0.5 / k, and each of the k with the lowest a weight of -0.5 / k. This makes
   the long leg 50% of NAV and the short leg 50% of NAV in notional terms
   (1/12 per position when k = 6).
7. All other futures get zero weight. If fewer than 6 futures are eligible, hold
   no positions.
8. Hold the weights until the next month-end rebalance.

Implementation notes
* lookback = 253 rows gives the 252 daily returns. Missing prices are not
  forward-filled: a return next to a missing price is missing. A non-finite
  return (zero previous price) is also treated as missing.
* A future whose sample has no market return below its mean (sum of d squared
  is zero) has no downside beta and is not eligible.
* Ties in downside beta keep the universe order (stable ascending sort), so
  among tied markets the earlier ones fall towards the short leg.
* The engine's one forced initial decision is not a month-end; there the window
  ends at that date.
* Contracts are large (one E-mini S&P 500 is about $300k). With positions of
  1/12 of NAV, holding the exact weights needs an account of several million
  dollars.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "ES=F"
WINDOW = 252
MIN_OBS = 200
MIN_ELIGIBLE = 6
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F",
        "ZN=F", "ZB=F",
        "CL=F", "NG=F",
        "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F",
        "LE=F", "HE=F",
        "6E=F", "6J=F", "6B=F", "6A=F",
    ]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = (prices / prices.shift(1) - 1.0).iloc[-WINDOW:]
        returns = returns.replace([np.inf, -np.inf], np.nan)
        market = returns[MARKET]

        betas: dict[str, float] = {}
        for ticker in self.universe:
            asset = returns[ticker]
            paired = asset.notna() & market.notna()
            if int(paired.sum()) < MIN_OBS:
                continue
            m = market[paired].to_numpy(dtype=float)
            r = asset[paired].to_numpy(dtype=float)
            downside = np.minimum(m - m.mean(), 0.0)
            denominator = float(np.sum(downside * downside))
            if denominator <= 0.0:
                continue
            betas[ticker] = float(np.sum((r - r.mean()) * downside)) / denominator

        target = {ticker: 0.0 for ticker in self.universe}
        if len(betas) < MIN_ELIGIBLE:
            return target

        ranked = sorted(betas, key=lambda ticker: betas[ticker])
        k = len(ranked) // 3
        for ticker in ranked[-k:]:
            target[ticker] = LEG_WEIGHT / k
        for ticker in ranked[:k]:
            target[ticker] = -LEG_WEIGHT / k
        return target
