"""Rolling maximum-Sharpe portfolio of five cryptocurrencies.

Paper: Ziadi Ellouze, N. and Gafsi, N. (2026), "Cryptocurrency Portfolio
Optimization Under Volatility and Tail Risk", Risks 14.
doi:10.3390/risks14110256

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, BNB-USD, SOL-USD and XRP-USD, on the daily crypto
   calendar (every day is a session).
2. Decide on the last session of each month.
3. Take the last 366 daily closes up to and including the decision date and
   compute 365 simple daily returns for each coin. If any of the five coins
   lacks a full set of these returns, hold no position.
4. Compute the vector of mean daily returns (mu) and the sample covariance
   matrix (Sigma, ddof = 1) from these 365 returns. The risk-free rate is zero.
5. Choose long-only weights that sum to 1, with no per-coin cap, maximising
   (w'mu) / sqrt(w'Sigma w).
6. Solve exactly by checking all 31 non-empty subsets of the coins: for each
   subset compute w proportional to the inverse of the subset covariance times
   the subset mean, scaled to sum to 1. Keep only solutions where the unscaled
   weights have a positive sum and every weight is non-negative, and pick the
   one with the highest Sharpe ratio. Coins outside the subset get weight 0.
7. If no coin has a positive mean return, hold the long-only minimum-variance
   portfolio instead. It is found over the same subsets, with w proportional to
   the inverse of the subset covariance times a vector of ones, keeping
   non-negative solutions and picking the lowest variance.
8. The portfolio is fully invested (weights sum to 100% of NAV), with no
   leverage and no short positions, and is held until the next month-end
   decision.

Implementation notes
* Missing closes are never forward-filled: a coin with any missing close in the
  366-row window means no position (all weights zero).
* Subsets are enumerated as bit masks. A subset with a singular covariance
  matrix is skipped.
* Weights between -1e-10 and 0 are rounding noise: they are set to 0 and the
  portfolio is renormalised. Exact ties keep the first subset enumerated.
* The engine's one forced initial decision is not a month-end; the same rule is
  applied to the window ending on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_CLOSES = 366
TOLERANCE = 1e-10


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "BNB-USD", "SOL-USD", "XRP-USD"]
    rebalance = "M"
    lookback = N_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        closes = prices[self.universe].iloc[-N_CLOSES:]
        if len(closes) < N_CLOSES or closes.isna().to_numpy().any():
            return flat

        values = closes.to_numpy(dtype=float)
        returns = values[1:] / values[:-1] - 1.0
        if not np.isfinite(returns).all():
            return flat

        mu = returns.mean(axis=0)
        sigma = np.cov(returns, rowvar=False, ddof=1)
        use_max_sharpe = bool((mu > 0.0).any())

        n = len(self.universe)
        best_score = -np.inf
        best_weights: np.ndarray | None = None
        for mask in range(1, 1 << n):
            idx = [i for i in range(n) if mask & (1 << i)]
            cov = sigma[np.ix_(idx, idx)]
            if np.linalg.matrix_rank(cov) < len(idx):
                continue
            target = mu[idx] if use_max_sharpe else np.ones(len(idx))
            raw = np.linalg.solve(cov, target)
            total = float(raw.sum())
            if not total > 0.0:
                continue
            sub = raw / total
            if (sub < -TOLERANCE).any():
                continue
            sub = np.clip(sub, 0.0, None)
            sub = sub / sub.sum()

            variance = float(sub @ cov @ sub)
            if not variance > 0.0:
                continue
            if use_max_sharpe:
                score = float(sub @ mu[idx]) / float(np.sqrt(variance))
            else:
                score = -variance
            if score > best_score:
                best_score = score
                best_weights = np.zeros(n)
                best_weights[idx] = sub

        if best_weights is None:
            return flat
        return {t: float(w) for t, w in zip(self.universe, best_weights)}
