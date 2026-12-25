"""Cross-market lead-lag LASSO on futures.

Paper: Rapach, D. E., Strauss, J., Tu, J. and Zhou, G. (2019), "Industry Return
Predictability: A Machine Learning Approach", The Journal of Financial Data
Science 1(3). doi:10.3905/jfds.2019.1.3.009

Rules (meta.json "rules"):
1. Universe: the 22 futures ES=F, NQ=F, RTY=F, ZT=F, ZF=F, ZN=F, ZB=F, CL=F,
   NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F,
   6A=F, 6C=F. Decide on the last session of each month.
2. Take each market's month-end price as its last available close in each
   calendar month, up to and including the decision date. The monthly return is
   the ratio of consecutive month-end prices minus 1.
3. Estimation window: the most recent 30 pairs of (returns of all markets in
   month s-1, return of the target market in month s), the last pair ending at
   the decision month. If fewer than 30 pairs are available, use all of them,
   but at least 24; otherwise hold no positions.
4. A market is eligible on a decision date only if it has a valid monthly return
   in every month the window needs. Only eligible markets are used as
   predictors, forecast and traded. If fewer than 10 are eligible, hold no
   positions.
5. For each target market, the candidate predictors are the previous month's
   returns of all eligible markets, including its own. Standardise each
   predictor over the window to mean 0 and standard deviation 1, and subtract
   the mean from the target returns.
6. Run LASSO, minimising (1/(2n))*sum of squared errors + lambda*sum of absolute
   coefficients, on a grid of 50 log-spaced lambdas from lambda_max (the
   smallest value that sets every coefficient to zero) down to 0.01*lambda_max.
7. For each lambda with at most 10 non-zero coefficients, compute the corrected
   AIC of the LASSO fit: n*ln(SSR/n) + 2k + 2k(k+1)/(n-k-1), with k = number of
   non-zero coefficients + 1. Choose the lambda with the lowest value.
8. Post-LASSO: refit ordinary least squares with an intercept on only the
   selected predictors, and apply it to the decision month's returns to forecast
   next month's return. If no predictor is selected, the forecast is the mean
   target return over the window.
9. Rank eligible markets by forecast. With N eligible markets, let
   q = floor(N/5). Go long the q highest, each with weight +1/q, and short the q
   lowest, each with weight -1/q (100% long and 100% short notional). All other
   markets get weight 0.
10. Hold the positions until the next month-end decision.

Implementation notes
* The decision date's close is the current month's month-end price. At the
  engine's forced initial decision, which need not be a month-end, the latest
  close stands in for it.
* A month with no close, or a non-positive month-end price, gives no valid
  return.
* 30 pairs need 31 monthly returns, that is 32 month-end closes; lookback = 680
  sessions always contains them.
* LASSO is solved by cyclic coordinate descent on the Gram matrix, warm-started
  from the largest lambda down. All targets share the predictors, so they are
  solved together; sweeps stop when the largest coefficient change over all
  targets is below 1e-7, or after 1000 sweeps.
* Predictors are standardised with the population standard deviation (ddof=0).
  A predictor with zero variance gets coefficient 0.
* Ties in the corrected AIC go to the larger lambda. Ties in forecasts are
  ranked in the order of the instrument list.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_PAIRS = 30
MIN_PAIRS = 24
MIN_ELIGIBLE = 10
N_LAMBDAS = 50
LAMBDA_MIN_RATIO = 0.01
MAX_SELECTED = 10
TOLERANCE = 1e-7
MAX_SWEEPS = 1000
MIN_STD = 1e-12
BUCKET_DIVISOR = 5


def lasso_path(gram: np.ndarray, corr: np.ndarray) -> list[np.ndarray]:
    """LASSO coefficients (predictors x targets) for each lambda, largest first.

    ``gram`` is Z'Z/n and ``corr`` is Z'y/n with one column per target. Each
    target has its own grid, starting at its own lambda_max.
    """
    lambda_max = np.abs(corr).max(axis=0)
    beta = np.zeros_like(corr)
    path = []
    for ratio in np.geomspace(1.0, LAMBDA_MIN_RATIO, N_LAMBDAS):
        penalty = ratio * lambda_max
        for _ in range(MAX_SWEEPS):
            largest_change = 0.0
            for j in range(gram.shape[0]):
                scale = gram[j, j]
                if scale <= 0.0:
                    continue
                rho = corr[j] - gram[j] @ beta + scale * beta[j]
                new = np.sign(rho) * np.maximum(np.abs(rho) - penalty, 0.0) / scale
                largest_change = max(largest_change, float(np.abs(new - beta[j]).max()))
                beta[j] = new
            if largest_change < TOLERANCE:
                break
        path.append(beta.copy())
    return path


def select_predictors(z: np.ndarray, y_centred: np.ndarray, path: list[np.ndarray],
                      target: int) -> np.ndarray:
    """Indices of the predictors chosen by corrected AIC for one target."""
    n = z.shape[0]
    best_score = np.inf
    best = np.array([], dtype=int)
    for beta in path:
        coef = beta[:, target]
        selected = np.flatnonzero(coef)
        k = selected.size + 1
        if selected.size > MAX_SELECTED or n - k - 1 <= 0:
            continue
        ssr = float(((y_centred[:, target] - z @ coef) ** 2).sum())
        if ssr <= 0.0:
            continue
        score = n * np.log(ssr / n) + 2 * k + 2 * k * (k + 1) / (n - k - 1)
        if score < best_score:
            best_score = score
            best = selected
    return best


def forecast_returns(x: np.ndarray, y: np.ndarray, x_latest: np.ndarray) -> np.ndarray:
    """Post-LASSO OLS forecast of next month's return for every market."""
    n, p = x.shape
    mean = x.mean(axis=0)
    std = x.std(axis=0)
    varies = std > MIN_STD
    z = np.zeros_like(x)
    z[:, varies] = (x[:, varies] - mean[varies]) / std[varies]
    y_centred = y - y.mean(axis=0)

    path = lasso_path(z.T @ z / n, z.T @ y_centred / n)

    forecasts = y.mean(axis=0)
    for target in range(p):
        selected = select_predictors(z, y_centred, path, target)
        if selected.size == 0:
            continue
        design = np.column_stack([np.ones(n), x[:, selected]])
        coef = np.linalg.lstsq(design, y[:, target], rcond=None)[0]
        forecasts[target] = coef[0] + x_latest[selected] @ coef[1:]
    return forecasts


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "CL=F", "NG=F",
        "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F",
        "LE=F", "HE=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F",
    ]
    rebalance = "M"
    lookback = 680

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        closes = prices[self.universe]
        month_end = closes.groupby(closes.index.to_period("M")).last()
        month_end = month_end.where(month_end > 0.0)
        returns = (month_end / month_end.shift(1) - 1.0).iloc[1:]

        pairs = min(MAX_PAIRS, len(returns) - 1)
        if pairs < MIN_PAIRS:
            return flat

        window = returns.iloc[-(pairs + 1):].to_numpy(dtype=float)
        eligible = np.isfinite(window).all(axis=0)
        names = [t for t, ok in zip(self.universe, eligible) if ok]
        if len(names) < MIN_ELIGIBLE:
            return flat

        data = window[:, eligible]
        forecasts = forecast_returns(data[:-1], data[1:], data[-1])

        # Stable sort: equal forecasts keep the instrument-list order.
        order = np.argsort(-forecasts, kind="stable")
        bucket = len(names) // BUCKET_DIVISOR
        result = dict(flat)
        for i in order[:bucket]:
            result[names[i]] = 1.0 / bucket
        for i in order[-bucket:]:
            result[names[i]] = -1.0 / bucket
        return result
