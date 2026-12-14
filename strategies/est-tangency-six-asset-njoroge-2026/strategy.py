"""Estimated tangency portfolio on six asset-class ETFs.

Paper: Njoroge, P. (2026), "Price of Ignorance", The Journal of Portfolio
Management. doi:10.3905/jpm.2026.103

Rules (meta.json "rules"):
1. At each month-end, take the last 252 daily returns (adjusted closes) of SPY,
   EFA, IEF, VNQ, GLD and DBC.
2. Forecast expected returns as the trailing 252-day mean of daily returns for
   each ETF. Estimate the covariance as the sample covariance of the same window
   plus a ridge of 1% of the average variance on the diagonal.
3. The risk-free rate is zero. If no ETF has a positive mean forecast, hold 100%
   cash (all weights 0).
4. Otherwise solve the long-only tangency problem: minimise w'Sigma w subject to
   mu'w = 1 and w >= 0. Use projected gradient descent or an active-set method,
   dropping assets whose weight is negative and re-solving. Then rescale the
   weights to sum to 1.
5. Hold these weights fully invested (no leverage, no shorts) until the next
   month-end, with trades at the next close.

Implementation notes
* Returns are simple daily returns from adjusted closes; lookback = 260 sessions
  so the window always holds 253 prices (252 returns).
* The sample covariance uses ddof=1 (np.cov default). "Average variance" is the
  mean of the sample covariance's diagonal.
* Active-set method (as in the extraction notes): start with all six ETFs,
  solve Sigma_A x = mu_A, drop every asset with x <= 0 and re-solve until all
  remaining weights are positive. On the final set x'Sigma x = mu'x > 0, so the
  solution scaled to mu'w = 1 is positive; it is then rescaled to sum to 1, which
  is the same as x / sum(x). If the active set empties, hold cash.
* The engine's forced first decision is not a month-end; the same rule is
  applied to the latest 252 returns there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
RIDGE_FRACTION = 0.01


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "IEF", "VNQ", "GLD", "DBC"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in self.universe}
        rets = prices[self.universe].pct_change().iloc[-WINDOW:]
        if len(rets) < WINDOW or rets.isna().to_numpy().any():
            return cash

        r = rets.to_numpy(dtype=float)
        mu = r.mean(axis=0)
        if not np.any(mu > 0.0):
            return cash

        sigma = np.cov(r, rowvar=False)
        ridge = RIDGE_FRACTION * float(np.mean(np.diag(sigma)))
        sigma = sigma + ridge * np.eye(len(self.universe))

        active = list(range(len(self.universe)))
        x = np.zeros(0)
        while active:
            sub = sigma[np.ix_(active, active)]
            x = np.linalg.solve(sub, mu[active])
            keep = x > 0.0
            if keep.all():
                break
            active = [a for a, k in zip(active, keep) if k]
        if not active:
            return cash

        total = float(x.sum())
        if not np.isfinite(total) or total <= 0.0:
            return cash
        out = dict(cash)
        for a, xi in zip(active, x):
            out[self.universe[a]] = float(xi / total)
        return out
