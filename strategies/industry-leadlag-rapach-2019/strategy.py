"""Industry rotation from cross-industry lead-lag forecasts (LASSO).

Paper: Rapach, D. E., Strauss, J., Tu, J. and Zhou, G. (2019), "Industry Return
Predictability: A Machine Learning Approach", The Journal of Financial Data
Science 1(3). doi:10.3905/jfds.2019.1.3.009

Rules (meta.json "rules"):
1. Universe: the 30 sector and industry ETFs listed in instruments. Decide at
   the last session of each month.
2. Take each ETF's month-end adjusted closes from the available history (the
   last session of each month, including the current one) and compute simple
   monthly returns. Use at most the latest 32 monthly returns.
3. Build the training pairs: the predictors are the 30 ETF returns in month s-1
   and the target is one ETF's return in month s, for every s in the window
   whose two months are both available (at most 31 pairs). If there are fewer
   than 24 pairs, hold no positions.
4. Standardise each predictor over the training pairs (subtract its mean, divide
   by its standard deviation with ddof=0; a predictor with zero deviation is set
   to 0). Centre the target on its training mean.
5. For each of the 30 targets separately, fit a LASSO minimising
   (1/(2n))*sum of squared errors + lambda*sum of absolute coefficients. Solve by
   coordinate descent with warm starts over 50 log-spaced values of lambda, from
   lambda_max (the smallest value that sets all coefficients to zero) down to
   0.05*lambda_max.
6. Choose lambda by the corrected Akaike criterion
   AICc = n*ln(RSS/n) + 2k + 2k(k+1)/(n-k-1), where n is the number of pairs,
   RSS comes from the LASSO fit and k is the number of nonzero coefficients plus
   1 for the intercept. Consider only solutions with at most 10 nonzero
   coefficients. On a tie take the larger lambda.
7. Refit by ordinary least squares, with an intercept, using only the predictors
   with nonzero coefficients at the chosen lambda (post-LASSO). If none are
   selected, the forecast is the target's training mean.
8. Forecast next month's return for each ETF by applying its fitted model to the
   current month's 30 returns, standardised with the training means and
   deviations.
9. Rank the 30 forecasts. Go long the 6 highest, each with weight +1/6, and
   short the 6 lowest, each with weight -1/6 (100% long, 100% short). All other
   ETFs get weight 0. Break ties by the order of the instrument list.
10. Hold until the next month-end, when everything is re-estimated and
    rebalanced.

Implementation notes
* A month-end close is the last row of each calendar month in the window. The
  engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end.
* A month is available only if all 30 ETFs have a return for it. Pairs that use
  any other month are dropped. If the current month is unavailable, hold nothing.
* The 30 LASSO problems are independent and are solved side by side (vectorised
  over targets). Sweeps at each lambda stop once no coefficient of any target
  moves by 1e-6 or more, or after 500 sweeps.
* The OLS refit uses the standardised predictors. They have zero training mean,
  so the intercept is the target's training mean.
* Ties: one ranking, in which the ETF listed earlier ranks higher. The longs are
  its first 6 and the shorts its last 6, so the two legs never overlap.
* lookback = 700 sessions covers the 33 month-end closes needed for 32 returns.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = [
    "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XOP", "OIH", "XME",
    "GDX", "SLX", "WOOD", "MOO", "ITB", "XRT", "PBJ", "PEJ", "IHI", "XPH",
    "IBB", "IGV", "SMH", "IYT", "ITA", "IYZ", "KBE", "KIE", "IAI", "IYR",
]
MAX_RETURNS = 32
MIN_PAIRS = 24
N_LAMBDAS = 50
LAMBDA_MIN_RATIO = 0.05
MAX_NONZERO = 10
TOL = 1e-6
MAX_SWEEPS = 500
ZERO_STD = 1e-12
RSS_FLOOR = 1e-12
N_SIDE = 6
SIDE_WEIGHT = 1.0 / 6.0


def _select_supports(z: np.ndarray, y_centred: np.ndarray) -> np.ndarray:
    """LASSO path per target; return the AICc-chosen predictors (p x targets, bool)."""
    n, p = z.shape
    m = y_centred.shape[1]
    gram = z.T @ z / n
    grad = z.T @ y_centred / n  # z'(residual) / n, starting from zero coefficients
    lambda_max = np.abs(grad).max(axis=0)
    coef = np.zeros((p, m))
    best_score = np.full(m, np.inf)
    best_support = np.zeros((p, m), dtype=bool)

    # From the largest lambda down, each fit warm-started from the previous one.
    for ratio in np.geomspace(1.0, LAMBDA_MIN_RATIO, N_LAMBDAS):
        lam = lambda_max * ratio
        for _ in range(MAX_SWEEPS):
            largest_change = 0.0
            for j in range(p):
                scale = gram[j, j]
                if scale == 0.0:
                    continue
                rho = grad[j] + scale * coef[j]
                updated = np.sign(rho) * np.maximum(np.abs(rho) - lam, 0.0) / scale
                delta = updated - coef[j]
                if np.any(delta):
                    grad = grad - np.outer(gram[:, j], delta)
                    coef[j] = updated
                    largest_change = max(largest_change, float(np.abs(delta).max()))
            if largest_change < TOL:
                break

        support = coef != 0.0
        nonzero = support.sum(axis=0)
        k = nonzero + 1
        dof = n - k - 1
        rss = np.maximum(((y_centred - z @ coef) ** 2).sum(axis=0), RSS_FLOOR)
        score = n * np.log(rss / n) + 2 * k + 2 * k * (k + 1) / np.where(dof > 0, dof, 1)
        # Strictly lower only, so a tie keeps the larger lambda.
        better = (nonzero <= MAX_NONZERO) & (dof > 0) & (score < best_score)
        best_score = np.where(better, score, best_score)
        best_support[:, better] = support[:, better]

    return best_support


class Strategy(BaseStrategy):
    universe = list(ETFS)
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        last_of_month = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = prices.loc[last_of_month, self.universe]
        closes = month_end.to_numpy(dtype=float)
        returns = (closes[1:] / closes[:-1] - 1.0)[-MAX_RETURNS:]
        if len(returns) == 0:
            return flat

        available = np.isfinite(returns).all(axis=1)
        if not available[-1]:
            return flat

        usable = available[:-1] & available[1:]
        x = returns[:-1][usable]
        y = returns[1:][usable]
        if len(x) < MIN_PAIRS:
            return flat

        x_mean = x.mean(axis=0)
        x_std = x.std(axis=0)
        varies = x_std > ZERO_STD
        divisor = np.where(varies, x_std, 1.0)
        z = np.where(varies, (x - x_mean) / divisor, 0.0)
        z_current = np.where(varies, (returns[-1] - x_mean) / divisor, 0.0)

        y_mean = y.mean(axis=0)
        y_centred = y - y_mean
        supports = _select_supports(z, y_centred)

        forecast = y_mean.copy()
        for i in range(len(self.universe)):
            chosen = np.flatnonzero(supports[:, i])
            if chosen.size == 0:
                continue
            beta = np.linalg.lstsq(z[:, chosen], y_centred[:, i], rcond=None)[0]
            forecast[i] += float(z_current[chosen] @ beta)

        order = np.argsort(-forecast, kind="stable")
        target = dict(flat)
        for i in order[:N_SIDE]:
            target[self.universe[int(i)]] = SIDE_WEIGHT
        for i in order[-N_SIDE:]:
            target[self.universe[int(i)]] = -SIDE_WEIGHT
        return target
