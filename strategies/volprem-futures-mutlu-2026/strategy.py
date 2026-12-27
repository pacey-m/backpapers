"""Cross-asset futures volatility-premium timing with EGARCH forecasts.

Paper: Mutlu, S. (2026), "Borsa İstanbul geleneksel, sürdürülebilirlik, katılım
ve kurumsal yönetim endekslerinde risk-getiri ilişkisi: EGARCH-M yaklaşımıyla
karşılaştırmalı bir analiz", Business and Management Studies: An International
Journal 14(5), 2242-2256. doi:10.15295/bmij.v14i5.2886

Rules (meta.json "rules"):
1. Decide on the last session of each week, separately for each of the ten
   futures: ES=F, ZN=F, GC=F, CL=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F and 6J=F.
2. For a market, take its daily log returns ln(1 + simple return of the
   back-adjusted price) up to and including the decision date, after dropping
   missing prices. Keep the most recent 650 returns, or all of them if there are
   fewer. If there are fewer than 554, the market's weight is 0.
3. Let e_t be each return minus the mean of the window, s2 the variance of e_t
   over the window, and z_t = e_t / sigma_t.
4. Model the conditional variance as an EGARCH(1,1) with variance targeting:
   ln(sigma2_{t+1}) = (1 - beta) * ln(s2) + alpha * (|z_t| - sqrt(2/pi))
   + gamma * z_t + beta * ln(sigma2_t). Start with sigma2_1 = s2, and after each
   step limit ln(sigma2) to the range ln(s2) - 10 to ln(s2) + 10.
5. At every weekly decision, re-estimate the parameters on the window by
   Gaussian quasi-likelihood over a fixed grid: alpha in {0.05, 0.10, 0.15,
   0.20, 0.30}, gamma in {-0.20, -0.15, -0.10, -0.05, 0, 0.05, 0.10}, beta in
   {0.80, 0.85, 0.90, 0.95, 0.98}. Choose the combination with the largest sum
   of -0.5 * (ln(sigma2_t) + e_t^2 / sigma2_t) over observations 51 to the last
   one.
6. With the chosen parameters, compute the one-step-ahead volatility sigma
   (square root of the variance). The current forecast is sigma_{N+1}, where N
   is the number of returns in the window.
7. Take the median of the last 504 one-step-ahead volatility values ending with,
   and including, the current forecast, all from the same fitted model.
8. If the current forecast is strictly above that median, the market's target
   weight is +0.10 (long, notional 10% of NAV). Otherwise it is 0. There are no
   short positions.
9. The ten slots are fixed. The weight of an inactive market is not given to the
   others, so gross exposure ranges from 0% to 100% of NAV.
10. Each market is expected to be flat roughly half of the time.

Implementation notes
* lookback = 700 sessions leaves a buffer above the 651 prices needed for 650
  returns, in case some prices are missing.
* Missing prices are dropped before returns are taken, so a return can span a
  gap. A market with no price on the decision date uses its returns up to its
  last available price. Non-finite returns, including any simple return of -1 or
  below, are dropped before counting.
* s2 uses ddof=0. If it is zero or not finite, the weight is 0.
* The filter runs once over time for all 175 parameter combinations at once. The
  grid is ordered alpha, then gamma, then beta (each ascending), so a likelihood
  tie goes to the first combination.
* The likelihood uses t = 51..N and excludes the forecast at N+1.
* Rule 10 describes the expected behaviour and adds no constraint.
* All ten target weights are returned at every decision.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_RETURNS = 650
MIN_RETURNS = 554
BURN_IN = 50
MEDIAN_WINDOW = 504
SLOT = 0.10
LOG_VAR_BAND = 10.0
MEAN_ABS_Z = math.sqrt(2.0 / math.pi)

ALPHAS = [0.05, 0.10, 0.15, 0.20, 0.30]
GAMMAS = [-0.20, -0.15, -0.10, -0.05, 0.0, 0.05, 0.10]
BETAS = [0.80, 0.85, 0.90, 0.95, 0.98]
GRID = np.array([(a, g, b) for a in ALPHAS for g in GAMMAS for b in BETAS])


def log_returns(series: pd.Series) -> np.ndarray:
    """The most recent daily log returns, with missing and invalid values dropped."""
    values = series.dropna().to_numpy(dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        simple = values[1:] / values[:-1] - 1.0
    simple = simple[np.isfinite(simple) & (simple > -1.0)]
    return np.log1p(simple)[-MAX_RETURNS:]


def fitted_volatility(e: np.ndarray, s2: float) -> np.ndarray:
    """sigma_1 .. sigma_{N+1} of the grid EGARCH with the highest quasi-likelihood."""
    alpha, gamma, beta = GRID[:, 0], GRID[:, 1], GRID[:, 2]
    n = len(e)
    target = math.log(s2)
    low, high = target - LOG_VAR_BAND, target + LOG_VAR_BAND
    omega = (1.0 - beta) * target

    log_var = np.empty((n + 1, len(GRID)))
    log_var[0] = target
    for t in range(n):
        z = e[t] * np.exp(-0.5 * log_var[t])
        step = omega + alpha * (np.abs(z) - MEAN_ABS_Z) + gamma * z + beta * log_var[t]
        log_var[t + 1] = np.clip(step, low, high)

    used = log_var[BURN_IN:n]
    squared = (e[BURN_IN:] ** 2)[:, None]
    likelihood = -0.5 * np.sum(used + squared * np.exp(-used), axis=0)
    best = int(np.argmax(likelihood))
    return np.exp(0.5 * log_var[:, best])


def high_volatility(series: pd.Series) -> bool:
    """True if the current forecast is strictly above its trailing median."""
    returns = log_returns(series)
    if len(returns) < MIN_RETURNS:
        return False
    e = returns - returns.mean()
    s2 = float(np.var(e))
    if not math.isfinite(s2) or s2 <= 0.0:
        return False
    sigma = fitted_volatility(e, s2)
    return bool(sigma[-1] > np.median(sigma[-MEDIAN_WINDOW:]))


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "GC=F", "CL=F", "HG=F", "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: (SLOT if high_volatility(prices[t]) else 0.0) for t in self.universe}
