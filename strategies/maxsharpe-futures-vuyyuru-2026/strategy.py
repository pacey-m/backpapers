"""Long-only maximum-Sharpe allocation across eight futures markets.

Paper: Vuyyuru, A. (2026), "An Empirical Evaluation of Portfolio Optimisation in
US Technology Equities", SSRN. doi:10.2139/ssrn.7808838
(Applying the method to futures, with monthly re-estimation, is an extension of
the paper; see meta.json "replication".)

Rules (meta.json "rules"):
1. Universe: the eight futures ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, 6E=F and
   6J=F. Decide at the last session of each month.
2. Take the sessions up to and including the decision date on which all eight
   have a price, keep the last 253 of them, and compute 252 simple daily returns
   for each market.
3. Estimate the vector of mean daily returns (mu) and the sample covariance
   matrix of daily returns (Sigma, divisor n-1) from these 252 returns. The
   risk-free rate is zero, since futures returns are already excess returns.
4. Choose weights w that maximise (w'mu) / sqrt(w'Sigma w), subject to every
   weight being at least zero and the weights summing to 1. There is no cap on a
   single market, so the portfolio may be concentrated in one.
5. Solve this exactly by checking every non-empty subset of the eight markets
   (255 subsets): for subset S compute y = inverse(Sigma_S) mu_S, keep the
   subset only if every element of y is strictly positive, and score it by
   mu_S'y. Take the kept subset with the highest score, set its weights to y
   divided by the sum of y, and give all other markets zero weight.
6. If no market has a positive mean return over the window (no subset is kept),
   hold nothing until the next month-end.
7. If fewer than 253 common sessions are available, hold nothing.
8. Weights are notional exposure as a fraction of NAV, so gross exposure is 100%
   (no leverage, no short positions). Hold the target weights until the next
   month-end.

Implementation notes
* lookback = 300 sessions leaves room to drop sessions where any market lacks a
  price and still keep 253 common ones.
* y is found with np.linalg.solve; a subset with a singular covariance matrix is
  skipped. Subsets are visited in a fixed order (bit masks 1 to 255) and the best
  is replaced only on a strictly higher score.
* No annualisation: it does not change the optimum.
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = ["ES=F", "ZN=F", "CL=F", "GC=F", "HG=F", "ZC=F", "6E=F", "6J=F"]
RETURN_SESSIONS = 252


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "CL=F", "GC=F", "HG=F", "ZC=F", "6E=F", "6J=F"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in MARKETS}

        common = prices[MARKETS].dropna()
        if len(common) < RETURN_SESSIONS + 1:
            return flat

        window = common.iloc[-(RETURN_SESSIONS + 1):]
        returns = window.pct_change().iloc[1:]
        mu = returns.mean().to_numpy()
        sigma = returns.cov().to_numpy()

        best_score = -math.inf
        best_subset: list[int] = []
        best_y = np.zeros(0)
        for mask in range(1, 2 ** len(MARKETS)):
            subset = [i for i in range(len(MARKETS)) if mask & (1 << i)]
            try:
                y = np.linalg.solve(sigma[np.ix_(subset, subset)], mu[subset])
            except np.linalg.LinAlgError:
                continue
            if not (np.isfinite(y).all() and (y > 0.0).all()):
                continue
            score = float(mu[subset] @ y)
            if score > best_score:
                best_score = score
                best_subset = subset
                best_y = y

        if not best_subset:
            return flat

        total = float(best_y.sum())
        target = dict(flat)
        for i, value in zip(best_subset, best_y):
            target[MARKETS[i]] = float(value) / total
        return target
