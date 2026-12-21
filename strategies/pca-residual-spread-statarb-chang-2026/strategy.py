"""PCA residual spread contrarian statistical arbitrage (S&P 500).

Paper: Chang, M. (2026), "Amortized Neural Filtering for Calibrated Posteriors
in Statistical Arbitrage", Proceedings of the 7th ACM International Conference
on AI in Finance (ICAIF '26). doi:10.1145/3858063.3858894. arXiv:2610.25802.
Only the paper's baseline rule is implemented, not the neural filter.

Rules (meta.json "rules"):
1. Decide at the last session of each month using the closes of the S&P 500
   members on that date. Keep only stocks with a full, gap-free close history
   over the last 253 sessions.
2. Compute daily simple returns over the last 252 sessions. Standardize each
   stock's returns by its own mean and standard deviation over that window.
3. Take the correlation matrix of the stocks' returns over the 252 sessions and
   its top 3 eigenvectors. Build 3 factor return series,
   F_k,t = sum_i (v_k,i / sigma_i) * R_i,t, using the raw returns R and the
   stock standard deviations sigma_i.
4. For each stock, regress its raw daily returns on the 3 factor series, with
   an intercept, over the 252 sessions. The residual series is the stock's
   residual return.
5. Cumulate the residuals over the last 60 sessions to get the spread S. The
   signal is d = (S_last - mean(S over the 60 days)) / std(S over the 60 days),
   clipped to [-3, 3]. Drop stocks with zero std.
6. Raw weight = -d, so a stock above its window mean is shorted and one below
   it is bought. Subtract the cross-sectional mean of the raw weights so the
   weights sum to zero, then divide by the sum of absolute weights so gross
   exposure is 1 (50% long, 50% short).
7. Hold the weights until the next month-end, when the whole procedure is
   repeated (about 20 sessions per hold). Stocks that drop out of the index or
   lose history get weight 0. No cash earns interest.

Implementation notes
* "Gap-free history" = no NaN in any of the last 253 closes; stocks whose
  returns are not finite (e.g. a zero price) or whose 252-day return standard
  deviation is zero are also skipped, since they cannot be standardized.
* Standard deviations use ddof=1 (sample std), both for sigma_i and for the
  60-day spread std. The correlation matrix is Z'Z / (T - 1) of the
  standardized returns, eigen-decomposed with np.linalg.eigh; the eigenvectors
  of the 3 largest eigenvalues are used. Eigenvector signs are arbitrary but do
  not affect the residuals.
* The regression is ordinary least squares on [1, F1, F2, F3] for all stocks at
  once (np.linalg.lstsq).
* The rules set no minimum number of stocks. As a purely technical guard, if
  fewer than 4 stocks qualify (too few for 3 eigenvectors plus a cross-section)
  or the weights are degenerate, the strategy goes flat (returns {}). The
  extraction notes' "50 stocks" threshold is not in the rules and is not used.
* The engine's forced first decision is not a month-end; the same procedure is
  applied on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 253          # closes needed (252 returns)
N_FACTORS = 3
SPREAD_WINDOW = 60
CLIP = 3.0
MIN_STOCKS = N_FACTORS + 1


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = HISTORY

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HISTORY:
            return {}
        window = prices.iloc[-HISTORY:]
        window = window.loc[:, window.notna().all(axis=0)]
        if window.shape[1] < MIN_STOCKS:
            return {}

        closes = window.to_numpy(dtype=float)
        rets = closes[1:] / closes[:-1] - 1.0                    # T x N raw returns
        tickers = np.asarray(window.columns)

        finite = np.isfinite(rets).all(axis=0)
        sigma = rets.std(axis=0, ddof=1)
        ok = finite & np.isfinite(sigma) & (sigma > 0.0)
        rets, sigma, tickers = rets[:, ok], sigma[ok], tickers[ok]
        if rets.shape[1] < MIN_STOCKS:
            return {}

        t_obs = rets.shape[0]
        z = (rets - rets.mean(axis=0)) / sigma
        corr = (z.T @ z) / (t_obs - 1)
        _, eigvecs = np.linalg.eigh(corr)                        # ascending eigenvalues
        top = eigvecs[:, -N_FACTORS:]                            # N x 3
        factors = rets @ (top / sigma[:, None])                  # T x 3

        x = np.column_stack([np.ones(t_obs), factors])
        beta, *_ = np.linalg.lstsq(x, rets, rcond=None)
        resid = rets - x @ beta                                  # T x N

        spread = np.cumsum(resid[-SPREAD_WINDOW:], axis=0)       # 60 x N
        s_mean = spread.mean(axis=0)
        s_std = spread.std(axis=0, ddof=1)
        valid = np.isfinite(s_std) & (s_std > 0.0)
        if valid.sum() < MIN_STOCKS:
            return {}

        d = (spread[-1, valid] - s_mean[valid]) / s_std[valid]
        d = np.clip(d, -CLIP, CLIP)
        raw = -d
        raw = raw - raw.mean()
        gross = float(np.abs(raw).sum())
        if not np.isfinite(gross) or gross <= 0.0:
            return {}
        w = raw / gross

        return {
            str(t): float(v)
            for t, v in zip(tickers[valid], w)
            if np.isfinite(v) and v != 0.0
        }
