"""Beta-GMM risk-premium tangency portfolio on sector ETFs.

Paper: Arismendi-Zambrano, J., Guidolin, M. and Lozano, M. (2026), "The
Efficiency vs. Pricing Accuracy Tradeoff in GMM Estimation of Multifactor
Linear Asset Pricing Models", Journal of Business and Economic Statistics.
doi:10.1080/07350015.2026.2743244

Rules (meta.json "rules"):
1. On the last session of each month, take the last 504 sessions of adjusted
   closes for all 14 tickers and compute daily simple returns (503 returns).
2. Excess returns: subtract the SHY daily return from each sector ETF's daily
   return. Factors: MKT = SPY - SHY; SMB = IWM - SPY; HML = IWD - IWF.
3. First pass (time series): for each sector ETF, run an OLS regression of its
   daily excess return on a constant and the three factors over the window.
   Keep the three slope coefficients (betas) and the residual variance.
4. Second pass (Beta-GMM with identity weighting, equivalent to a
   cross-sectional OLS): regress the nine sector ETFs' mean daily excess
   returns over the window on their three betas without an intercept. The
   three coefficients are the estimated factor risk premia lambda.
5. Expected daily excess return of each sector ETF: mu_i = beta_i . lambda.
6. Covariance: Sigma = B Sigma_f B' + diag(residual variances), where B is the
   9x3 beta matrix and Sigma_f is the sample covariance of the three factors.
7. Raw tangency weights: w = inverse(Sigma) . mu. Scale w so that the sum of
   absolute weights equals 1. Long and short positions are allowed.
8. If the sum of absolute raw weights is zero or not finite, hold no positions
   (all cash). Uninvested capital earns nothing.
9. SPY, IWM, IWD, IWF and SHY always get weight 0. Weights are held until the
   next month-end rebalance.

Implementation notes
* Rows with any NaN across the 14 tickers are dropped before computing
  returns. If fewer than 504 sessions are available, all available sessions are
  used provided there are at least 252 returns; otherwise all weights are zero.
* Both passes use numpy least squares (lstsq).
* Residual variance is the unbiased OLS estimate SSR / (T - 4) (constant plus
  three slopes); Sigma_f is the sample covariance with ddof = 1.
* Sigma is inverted with numpy.linalg.solve; if it is singular, 1e-10 times the
  identity is added and the solve is retried.
* Scaling to gross exposure 1 keeps each weight's sign, so net exposure can
  differ from 1.
* The engine's forced first decision (not a month-end) uses the same rule on
  the latest window.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
AUX = ["SPY", "IWM", "IWD", "IWF", "SHY"]
WINDOW = 504
MIN_RETURNS = 252
RIDGE = 1e-10


class Strategy(BaseStrategy):
    universe = SECTORS + AUX
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        zero = {t: 0.0 for t in self.universe}
        px = prices[self.universe].iloc[-WINDOW:].dropna(how="any")
        rets = px.pct_change().iloc[1:]
        if len(rets) < MIN_RETURNS:
            return zero

        shy = rets["SHY"].to_numpy(dtype=float)
        excess = rets[SECTORS].to_numpy(dtype=float) - shy[:, None]       # T x 9
        factors = np.column_stack([
            rets["SPY"].to_numpy(dtype=float) - shy,
            rets["IWM"].to_numpy(dtype=float) - rets["SPY"].to_numpy(dtype=float),
            rets["IWD"].to_numpy(dtype=float) - rets["IWF"].to_numpy(dtype=float),
        ])                                                                  # T x 3
        n_obs = factors.shape[0]

        # First pass: time-series OLS with a constant.
        design = np.column_stack([np.ones(n_obs), factors])                 # T x 4
        coef, _, _, _ = np.linalg.lstsq(design, excess, rcond=None)         # 4 x 9
        betas = coef[1:, :].T                                               # 9 x 3
        resid = excess - design @ coef
        resid_var = (resid ** 2).sum(axis=0) / (n_obs - design.shape[1])    # 9

        # Second pass: cross-sectional OLS without intercept.
        mean_excess = excess.mean(axis=0)                                   # 9
        lam, _, _, _ = np.linalg.lstsq(betas, mean_excess, rcond=None)      # 3
        mu = betas @ lam                                                    # 9

        # Factor-model covariance.
        sigma_f = np.cov(factors, rowvar=False, ddof=1)                     # 3 x 3
        sigma = betas @ sigma_f @ betas.T + np.diag(resid_var)              # 9 x 9

        try:
            raw = np.linalg.solve(sigma, mu)
        except np.linalg.LinAlgError:
            try:
                raw = np.linalg.solve(sigma + RIDGE * np.eye(len(SECTORS)), mu)
            except np.linalg.LinAlgError:
                return zero

        gross = float(np.abs(raw).sum())
        if not np.isfinite(gross) or gross == 0.0 or not np.all(np.isfinite(raw)):
            return zero

        scaled = raw / gross
        out = dict(zero)
        for ticker, w in zip(SECTORS, scaled):
            out[ticker] = float(w)
        return out
