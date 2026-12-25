"""Market-hedged mean-variance portfolio of four tech stocks.

Paper: Clifford, P. (2026), "Evaluation of Portfolio Risk, Performance, and
Diversification: Evidence from AAPL, Amazon, GOOG, META, and SPY", SSRN.
doi:10.2139/ssrn.7672142

Rules (meta.json "rules"):
1. At the last session of each month, take the last 252 daily simple returns
   (253 adjusted closes) of AAPL, AMZN, GOOG, META and SPY, up to and including
   that date.
2. Compute the vector of mean daily returns and the sample covariance matrix
   (ddof = 1) of the five assets.
3. Find the long-only, fully invested weights (all weights non-negative, summing
   to 1) that maximise the Sharpe ratio with a risk-free rate of zero: portfolio
   mean return divided by portfolio standard deviation.
4. If none of the five assets has a positive mean return over the window, hold
   no positions until the next rebalance.
5. For each of the four stocks, estimate beta as the covariance of its daily
   returns with SPY's divided by the variance of SPY's returns, over the same
   252 returns.
6. Hold each stock at its optimised weight. Set the SPY position to minus the
   sum over the four stocks of (weight times beta). The optimiser's own SPY
   weight carries no position of its own, because it is cancelled by the hedge;
   it only reduces the weights of the stocks.
7. If the sum of absolute weights (four stocks plus SPY) exceeds 2, scale all
   positions down proportionally so that it equals 2.
8. Uninvested capital stays in cash. Positions are held until the next month-end
   rebalance.

Implementation notes
* The maximum-Sharpe problem is solved exactly: for each of the 31 non-empty
  subsets of the five assets, z solves cov_sub * z = mean_sub (least squares,
  which also covers a singular matrix). Subsets with every z > 0 are candidates
  with w = z / sum(z), and the candidate with the highest Sharpe ratio wins.
  Ties go to the first subset in enumeration order.
* If any of the five tickers has fewer than 253 valid closes, all weights are 0.
* The engine's one forced initial decision is not a month-end; the same rules
  are applied there to the trailing window.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STOCKS = ["AAPL", "AMZN", "GOOG", "META"]
HEDGE = "SPY"
ASSETS = STOCKS + [HEDGE]
RETURNS_WINDOW = 252
MAX_GROSS = 2.0


def max_sharpe_weights(mean: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """Long-only, fully invested maximum-Sharpe weights (all zero if none exists)."""
    n = len(mean)
    best_weights = np.zeros(n)
    best_sharpe = 0.0
    for mask in range(1, 2 ** n):
        members = [i for i in range(n) if mask & (1 << i)]
        cov_sub = cov[np.ix_(members, members)]
        z = np.linalg.lstsq(cov_sub, mean[members], rcond=None)[0]
        if not np.all(z > 0.0):
            continue
        w = z / z.sum()
        variance = float(w @ cov_sub @ w)
        if variance <= 0.0:
            continue
        sharpe = float(w @ mean[members]) / float(np.sqrt(variance))
        if sharpe > best_sharpe:
            best_sharpe = sharpe
            best_weights = np.zeros(n)
            best_weights[members] = w
    return best_weights


class Strategy(BaseStrategy):
    universe = ["AAPL", "AMZN", "GOOG", "META", "SPY"]
    rebalance = "M"
    lookback = RETURNS_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        window = prices[ASSETS].iloc[-(RETURNS_WINDOW + 1):]
        if len(window) < RETURNS_WINDOW + 1 or bool(window.isna().any().any()):
            return flat

        returns = window.pct_change().iloc[1:].to_numpy(dtype=float)
        mean = returns.mean(axis=0)
        cov = np.cov(returns, rowvar=False, ddof=1)
        if not np.any(mean > 0.0):
            return flat

        optimal = max_sharpe_weights(mean, cov)

        hedge_index = ASSETS.index(HEDGE)
        hedge_variance = float(cov[hedge_index, hedge_index])
        if hedge_variance <= 0.0:
            return flat
        betas = cov[:, hedge_index] / hedge_variance

        target = {t: float(optimal[ASSETS.index(t)]) for t in STOCKS}
        target[HEDGE] = 0.0 - sum(target[t] * float(betas[ASSETS.index(t)]) for t in STOCKS)

        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            target = {t: w * scale for t, w in target.items()}
        return target
