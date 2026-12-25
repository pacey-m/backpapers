"""G10 carry switched off in turbulent currency regimes.

Paper: Kritzman, M. P., Page, S. and Turkington, D. (2012), "Regime Shifts:
Implications for Dynamic Strategies (corrected)", Financial Analysts Journal
68(3). doi:10.2469/faj.v68.n3.3

Rules (meta.json "rules"):
1. Decisions are made on the last session of each week. Currencies are EUR, JPY,
   GBP, CHF, AUD, NZD, CAD, NOK, SEK (through their pairs against USD) and USD
   itself.
2. Daily returns: simple daily returns of the nine pairs' closing rates, using
   only dates on which all nine are present, up to and including the decision
   date.
3. Daily turbulence: for each day t that has at least 260 earlier daily returns,
   take the mean vector m and sample covariance matrix S of the 260 daily returns
   immediately before t (day t excluded). Turbulence
   d_t = (r_t - m)' S^-1 (r_t - m) / 9, using a pseudo-inverse for S.
4. Weekly turbulence: cut the daily turbulence series into non-overlapping blocks
   of 5 sessions counting backwards from the decision date (the latest block ends
   on the decision date; an incomplete oldest block is dropped). Each observation
   is the natural log of the mean d_t in its block. Use at most the latest 88
   observations. If fewer than 52 are available, hold no positions.
5. Regime model: at every decision, fit a two-state hidden Markov model with
   Gaussian emissions (each state has its own mean and variance) to these
   observations by Baum-Welch (EM).
6. EM starting values: the two state means are the average of the observations
   below their 80th percentile and the average of those at or above it; both
   variances equal the variance of all observations; transition matrix rows are
   (0.95, 0.05) for calm and (0.10, 0.90) for turbulent; initial state
   probabilities are 0.8 calm and 0.2 turbulent. Stop after 100 iterations or
   when the log-likelihood improves by less than 1e-6. Each state variance is
   floored at 1% of the variance of all observations.
7. The turbulent state is the state with the higher fitted mean. Take the
   filtered (forward-only) probability of each state at the latest observation
   and multiply by the fitted transition matrix to obtain next week's probability
   of the turbulent state.
8. If next week's probability of the turbulent state is above 0.5, set all nine
   weights to zero until a later weekly decision says otherwise.
9. Otherwise build the carry portfolio. For each currency, take its annual
   interest rate minus the USD rate from the engine's pair rate differences on
   the decision date: use the difference as given for XXX_USD pairs and with its
   sign reversed for USD_XXX pairs; USD itself is 0.
10. Rank all ten currencies by this value. Go long the three highest and short
    the three lowest, each with a size of 1/3 of NAV; the other four get zero.
    Break ties by the order USD, EUR, JPY, GBP, CHF, AUD, NZD, CAD, NOK, SEK
    (earlier ranks higher).
11. Translate to pair weights: for XXX_USD pairs (EUR, GBP, AUD, NZD) a long
    currency is +1/3 and a short is -1/3; for USD_XXX pairs (JPY, CHF, CAD, NOK,
    SEK) a long currency is -1/3 and a short is +1/3. If USD is among the
    selected six, it needs no position of its own, so only the other five pairs
    are traded.

Implementation notes
* lookback = 720 weekdays. 88 blocks of 5 turbulence values, each needing 260
  earlier returns, take 701 prices; the rest is a small buffer.
* Blocks are counted in sessions (rows of complete returns), not calendar weeks.
* The "variance of all observations" is the population variance (ddof = 0). The
  turbulence covariance is the sample covariance (ddof = 1). The 80th percentile
  uses linear interpolation.
* EM uses scaled forward-backward recursions. Emission densities are rescaled
  row by row (in log space) to avoid underflow. The initial state probabilities
  are updated as usual. A state with near-zero responsibility keeps its previous
  mean and variance (and transition row).
* No positions are held if the observations have zero variance, the two starting
  means coincide, the likelihood degenerates, or any pair's rate difference is
  missing.
* The decision is stateless: everything is recomputed from the history window.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    "EUR_USD", "USD_JPY", "GBP_USD", "USD_CHF", "AUD_USD",
    "NZD_USD", "USD_CAD", "USD_NOK", "USD_SEK",
]
# Tie-break order: earlier ranks higher.
CURRENCIES = ["USD", "EUR", "JPY", "GBP", "CHF", "AUD", "NZD", "CAD", "NOK", "SEK"]

TURB_WINDOW = 260
BLOCK = 5
MAX_OBS = 88
MIN_OBS = 52

CALM_QUANTILE = 80.0
INIT_TRANSITION = ((0.95, 0.05), (0.10, 0.90))
INIT_STATE = (0.8, 0.2)
MAX_ITER = 100
TOLERANCE = 1e-6
VAR_FLOOR_FRACTION = 0.01
MIN_RESPONSIBILITY = 1e-8

THRESHOLD = 0.5
N_SIDE = 3
SIZE = 1.0 / 3.0


def _turbulence(returns: np.ndarray, count: int) -> np.ndarray:
    """Turbulence of the latest ``count`` rows of ``returns``."""
    n_rows, n_assets = returns.shape
    diffs = np.empty((count, n_assets))
    covs = np.empty((count, n_assets, n_assets))
    for k, i in enumerate(range(n_rows - count, n_rows)):
        window = returns[i - TURB_WINDOW:i]
        diffs[k] = returns[i] - window.mean(axis=0)
        covs[k] = np.cov(window, rowvar=False)
    inverses = np.linalg.pinv(covs)
    return np.einsum("ij,ijk,ik->i", diffs, inverses, diffs) / n_assets


def _forward(
    x: np.ndarray,
    means: np.ndarray,
    variances: np.ndarray,
    trans: np.ndarray,
    init: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float] | None:
    """Scaled forward pass: (filtered probabilities, scales, emissions, log-likelihood)."""
    log_b = -0.5 * (np.log(2.0 * math.pi * variances) + (x[:, None] - means) ** 2 / variances)
    shift = log_b.max(axis=1)
    b = np.exp(log_b - shift[:, None])
    alpha = np.empty((len(x), 2))
    scale = np.empty(len(x))
    prior = init
    for t in range(len(x)):
        joint = prior * b[t]
        total = float(joint.sum())
        if not total > 0.0:
            return None
        scale[t] = total
        alpha[t] = joint / total
        prior = alpha[t] @ trans
    loglik = float(np.log(scale).sum() + shift.sum())
    return alpha, scale, b, loglik


def _next_turbulent_probability(x: np.ndarray) -> float | None:
    """Fit the two-state HMM and return next week's turbulent-state probability."""
    var_all = float(np.var(x))
    if not var_all > 0.0:
        return None
    cut = np.percentile(x, CALM_QUANTILE)
    low = x[x < cut]
    high = x[x >= cut]
    if len(low) == 0 or len(high) == 0:
        return None
    means = np.array([low.mean(), high.mean()])
    if means[0] == means[1]:
        return None
    variances = np.array([var_all, var_all])
    trans = np.array(INIT_TRANSITION)
    init = np.array(INIT_STATE)
    floor = VAR_FLOOR_FRACTION * var_all

    previous = -math.inf
    for _ in range(MAX_ITER):
        result = _forward(x, means, variances, trans, init)
        if result is None:
            return None
        alpha, scale, b, loglik = result
        if loglik - previous < TOLERANCE:
            break
        previous = loglik

        # Backward pass and expected state / transition counts.
        beta = np.ones((len(x), 2))
        for t in range(len(x) - 2, -1, -1):
            beta[t] = trans @ (b[t + 1] * beta[t + 1]) / scale[t + 1]
        gamma = alpha * beta
        gamma = gamma / gamma.sum(axis=1, keepdims=True)
        ahead = b[1:] * beta[1:] / scale[1:, None]
        xi_sum = trans * (alpha[:-1].T @ ahead)

        # Maximisation step.
        init = gamma[0]
        new_trans = trans.copy()
        new_means = means.copy()
        new_variances = variances.copy()
        for k in range(2):
            row_total = float(xi_sum[k].sum())
            if row_total > MIN_RESPONSIBILITY:
                new_trans[k] = xi_sum[k] / row_total
            weight = float(gamma[:, k].sum())
            if weight > MIN_RESPONSIBILITY:
                new_means[k] = float(gamma[:, k] @ x) / weight
                spread = float(gamma[:, k] @ (x - new_means[k]) ** 2) / weight
                new_variances[k] = max(spread, floor)
        trans, means, variances = new_trans, new_means, new_variances

    result = _forward(x, means, variances, trans, init)
    if result is None:
        return None
    filtered = result[0][-1]
    turbulent = 1 if means[1] >= means[0] else 0
    return float((filtered @ trans)[turbulent])


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "USD_JPY", "GBP_USD", "USD_CHF", "AUD_USD",
        "NZD_USD", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "W"
    lookback = 720

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in PAIRS}

        closes = prices[PAIRS].dropna().to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0
        n_obs = min(max(len(returns) - TURB_WINDOW, 0) // BLOCK, MAX_OBS)
        if n_obs < MIN_OBS:
            return flat

        daily = _turbulence(returns, n_obs * BLOCK)
        block_means = daily.reshape(n_obs, BLOCK).mean(axis=1)
        if not bool(np.all(np.isfinite(block_means) & (block_means > 0.0))):
            return flat

        probability = _next_turbulent_probability(np.log(block_means))
        if probability is None or not math.isfinite(probability) or probability > THRESHOLD:
            return flat

        # Each currency's interest rate minus the USD rate.
        rates = {"USD": 0.0}
        for pair in PAIRS:
            carry = ctx.carry.get(pair)
            if carry is None or not math.isfinite(carry):
                return flat
            base, quote = pair.split("_")
            if quote == "USD":
                rates[base] = float(carry)
            else:
                rates[quote] = -float(carry)

        # A stable sort keeps the CURRENCIES order among ties.
        ranked = sorted(CURRENCIES, key=lambda c: -rates[c])
        longs = ranked[:N_SIDE]
        shorts = ranked[-N_SIDE:]

        target = dict(flat)
        for pair in PAIRS:
            base, quote = pair.split("_")
            currency = base if quote == "USD" else quote
            direction = 1.0 if quote == "USD" else -1.0
            if currency in longs:
                target[pair] = direction * SIZE
            elif currency in shorts:
                target[pair] = -direction * SIZE
        return target
