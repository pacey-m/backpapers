"""1/N blended with estimated mean-variance on cross-asset futures.

Paper: Yuan, M. and Zhou, G. (2024), "Why Naive 1/N Diversification Is Not So
Naive, and How to Beat It?", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109023001175

Rules (meta.json "rules"):
1. Universe: ES=F, ZN=F, GC=F, CL=F, ZC=F, 6E=F, 6J=F (N = 7). Decide on the
   last session of each month.
2. Take daily simple returns of the back-adjusted futures prices up to and
   including the decision date, keeping only sessions where all seven markets
   have a return. Use the most recent T = 500 such returns, or all of them if
   fewer are available but at least 250. Futures returns are treated as excess
   returns.
3. Estimate the vector of mean daily returns mu and the daily covariance matrix S
   (maximum-likelihood form, dividing by T).
4. Equal-weight portfolio: w_e = 1/7 long in every future.
5. Estimated mean-variance portfolio with risk aversion gamma = 3:
   w_mv = (1/gamma) * ((T - N - 2) / T) * inverse(S) * mu. Its weights may be
   long or short and are not forced to sum to one.
6. Estimate the squared maximum Sharpe ratio (daily units):
   theta2_ml = mu' inverse(S) mu; theta2_u = ((T - N - 2) * theta2_ml - N) / T;
   s2_e = (w_e' mu)^2 / (w_e' S w_e); theta2 = max(theta2_u, s2_e).
7. Estimate the squared error of equal weighting:
   pi1 = w_e' S w_e - (2/gamma) * w_e' mu + theta2 / gamma^2, floored at 0.
8. Estimate the error of the estimated portfolio:
   c1 = (T - 2) * (T - N - 2) / ((T - N - 1) * (T - N - 4));
   pi2 = ((c1 - 1) * theta2 + c1 * N / T) / gamma^2.
9. Combination coefficient: delta = pi1 / (pi1 + pi2), clipped to 0 to 1.
10. Target weights (notional, as fractions of NAV):
    w = (1 - delta) * w_e + delta * w_mv.
11. If the sum of absolute weights exceeds 2, multiply all weights by 2 divided
    by that sum. Otherwise leave them unscaled.
12. If fewer than 250 common returns are available, or S cannot be inverted,
    hold the equal-weight portfolio w_e.

Implementation notes
* Returns are price / previous price - 1 with no forward-filling; any session
  with a missing (or non-finite) return in any market is dropped.
* lookback = 520 rows leaves a small margin over the 501 prices needed for 500
  returns, in case some sessions are dropped.
* inverse(S) * mu is computed with np.linalg.solve. A LinAlgError or a
  non-finite result counts as "S cannot be inverted".
* If pi1 + pi2 is not positive, delta = 0.
* All quantities are in daily units. Every decision returns a full set of
  target weights.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_RETURNS = 500
MIN_RETURNS = 250
GAMMA = 3.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "GC=F", "CL=F", "ZC=F", "6E=F", "6J=F"]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe]
        returns = closes / closes.shift(1) - 1.0
        returns = returns.replace([np.inf, -np.inf], np.nan).dropna()
        sample = returns.iloc[-MAX_RETURNS:].to_numpy(dtype=float)

        n = len(self.universe)
        t = len(sample)
        w_e = np.full(n, 1.0 / n)
        if t < MIN_RETURNS:
            return self._target(w_e)

        mu = sample.mean(axis=0)
        demeaned = sample - mu
        cov = demeaned.T @ demeaned / t
        try:
            inv_cov_mu = np.linalg.solve(cov, mu)
        except np.linalg.LinAlgError:
            return self._target(w_e)
        if not np.isfinite(inv_cov_mu).all():
            return self._target(w_e)

        w_mv = (1.0 / GAMMA) * ((t - n - 2) / t) * inv_cov_mu

        mean_e = float(w_e @ mu)
        var_e = float(w_e @ cov @ w_e)
        theta2_ml = float(mu @ inv_cov_mu)
        theta2_u = ((t - n - 2) * theta2_ml - n) / t
        s2_e = mean_e ** 2 / var_e
        theta2 = max(theta2_u, s2_e)

        pi1 = max(var_e - (2.0 / GAMMA) * mean_e + theta2 / GAMMA ** 2, 0.0)
        c1 = (t - 2) * (t - n - 2) / ((t - n - 1) * (t - n - 4))
        pi2 = ((c1 - 1.0) * theta2 + c1 * n / t) / GAMMA ** 2

        total = pi1 + pi2
        delta = min(max(pi1 / total, 0.0), 1.0) if total > 0.0 else 0.0

        target = (1.0 - delta) * w_e + delta * w_mv
        if not np.isfinite(target).all():
            return self._target(w_e)

        gross = float(np.abs(target).sum())
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross)
        return self._target(target)

    def _target(self, values: np.ndarray) -> dict[str, float]:
        return {ticker: float(value) for ticker, value in zip(self.universe, values)}
