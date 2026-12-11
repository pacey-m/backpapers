"""Real-time two-state regime overlay on the yen and the Swiss franc vs the dollar.

Paper: Varma, S. (2026), "Stable Parameters, Delayed Trades, Inflated Backtests:
The Role of Hindsight Regime Labels", The Journal of Portfolio Management.
doi:10.3905/jpm.2026.101

Rules (meta.json "rules"):
1. Universe: USD_JPY and USD_CHF. The traded position in each is short the pair,
   so the strategy is long JPY or CHF against USD.
2. Each day, for each pair separately, compute the daily log return of holding
   the currency against the dollar: r_t = -ln(P_t / P_{t-1}), where P is the
   pair's daily price (quoted as USD_XXX, so the minus sign turns it into the
   foreign currency's return).
3. Take the most recent 500 such daily returns, ending on the decision date. If
   fewer than 500 are available, hold no position in that pair.
4. Fit a two-state Gaussian hidden Markov model to these 500 returns with the
   Baum-Welch (EM) algorithm. Each state has its own mean and variance, and the
   model has a 2x2 transition matrix and initial state probabilities. Iterate
   until the log-likelihood improves by less than 1e-6, or for at most 200
   iterations.
5. After fitting, define the calm state as the state with the lower variance
   and the turbulent state as the one with the higher variance.
6. Run the forward (filtering) recursion with the fitted parameters over the
   same 500 returns. Take the filtered probability that the last observation
   (the decision date) is in the turbulent state. No smoothing, no future data.
7. If the turbulent probability is at most 0.5, target weight -0.5 in the pair.
   Otherwise target weight 0 in the pair.
8. Re-estimate the model and recompute both weights on every forex session
   (daily). Gross exposure is at most 1. Trades execute at the next session's
   close, as the engine does for all strategies.

Implementation notes
* Baum-Welch uses scaled forward-backward recursions. Emission densities are
  computed in log space with the per-observation maximum factored out, and that
  maximum is added back to the log-likelihood, so the likelihood is exact.
* Deterministic initialisation (extraction notes): both means = sample mean;
  variances = 0.5x and 2x the sample variance; transition matrix
  [[0.95, 0.05], [0.05, 0.95]]; initial probabilities [0.5, 0.5]. Variances are
  floored at 1e-10.
* Convergence is checked in the E-step: once the log-likelihood gains less than
  1e-6 over the previous iteration, the current parameters are the fit.
* NaN prices are dropped before computing returns. lookback = 520 weekdays
  gives a small buffer above the 501 prices needed for 500 returns.
* The target (-0.5 or 0) is re-sent every session, as rule 8 says the weights
  are recomputed daily.
* On a numerical failure (non-finite values, zero likelihood), the pair's
  current position is kept (value None), which is 0 when nothing is held.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
MAX_ITER = 200
TOL = 1e-6
VAR_FLOOR = 1e-10
THRESHOLD = 0.5
POSITION = -0.5


def _log_emissions(x: np.ndarray, mu: np.ndarray, var: np.ndarray) -> np.ndarray:
    """Log Gaussian densities, shape (n, 2)."""
    diff = x[:, None] - mu[None, :]
    return -0.5 * (np.log(2.0 * math.pi * var)[None, :] + diff ** 2 / var[None, :])


def _forward(log_b: np.ndarray, a: np.ndarray, pi: np.ndarray):
    """Scaled forward recursion. Returns (alpha, scaled B, c, log-likelihood)."""
    row_max = log_b.max(axis=1)
    b = np.exp(log_b - row_max[:, None])
    n = len(b)
    alpha = np.empty((n, 2))
    c = np.empty(n)
    prev = pi * b[0]
    c[0] = prev.sum()
    if not (c[0] > 0.0 and np.isfinite(c[0])):
        return None
    alpha[0] = prev / c[0]
    for t in range(1, n):
        prev = (alpha[t - 1] @ a) * b[t]
        c[t] = prev.sum()
        if not (c[t] > 0.0 and np.isfinite(c[t])):
            return None
        alpha[t] = prev / c[t]
    ll = float(np.log(c).sum() + row_max.sum())
    return alpha, b, c, ll


def _turbulent_probability(x: np.ndarray) -> float | None:
    """Fit a 2-state Gaussian HMM by Baum-Welch; filtered P(turbulent) at the end."""
    mean = float(x.mean())
    v = float(x.var())
    if not np.isfinite(v) or v <= 0.0:
        return None
    mu = np.array([mean, mean])
    var = np.maximum(np.array([0.5 * v, 2.0 * v]), VAR_FLOOR)
    a = np.array([[0.95, 0.05], [0.05, 0.95]])
    pi = np.array([0.5, 0.5])
    n = len(x)
    prev_ll = -np.inf

    for _ in range(MAX_ITER):
        fwd = _forward(_log_emissions(x, mu, var), a, pi)
        if fwd is None:
            return None
        alpha, b, c, ll = fwd
        if ll - prev_ll < TOL:
            break
        prev_ll = ll

        # Backward recursion (scaled with the forward constants).
        beta = np.empty((n, 2))
        beta[-1] = 1.0
        for t in range(n - 2, -1, -1):
            beta[t] = (a @ (b[t + 1] * beta[t + 1])) / c[t + 1]

        gamma = alpha * beta
        gamma = gamma / gamma.sum(axis=1, keepdims=True)
        xi = (alpha[:-1, :, None] * a[None, :, :]
              * (b[1:] * beta[1:])[:, None, :] / c[1:, None, None])
        xi_sum = xi.sum(axis=0)

        # M-step.
        a = xi_sum / xi_sum.sum(axis=1, keepdims=True)
        pi = gamma[0] / gamma[0].sum()
        g_sum = gamma.sum(axis=0)
        mu = (gamma * x[:, None]).sum(axis=0) / g_sum
        var = (gamma * (x[:, None] - mu[None, :]) ** 2).sum(axis=0) / g_sum
        var = np.maximum(var, VAR_FLOOR)
        if not (np.all(np.isfinite(a)) and np.all(np.isfinite(pi))
                and np.all(np.isfinite(mu)) and np.all(np.isfinite(var))):
            return None

    fwd = _forward(_log_emissions(x, mu, var), a, pi)
    if fwd is None:
        return None
    filtered = fwd[0][-1]
    turbulent = int(np.argmax(var))
    p = float(filtered[turbulent])
    return p if math.isfinite(p) else None


class Strategy(BaseStrategy):
    universe = ["USD_JPY", "USD_CHF"]
    rebalance = "D"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        out: dict[str, float | None] = {}
        for pair in self.universe:
            p = prices[pair].dropna()
            p = p[p > 0.0]
            if len(p) < WINDOW + 1:
                out[pair] = 0.0
                continue
            r = -np.log(p.to_numpy(dtype=float)[1:] / p.to_numpy(dtype=float)[:-1])
            x = r[-WINDOW:]
            if not np.all(np.isfinite(x)):
                out[pair] = None
                continue
            prob = _turbulent_probability(x)
            if prob is None:
                out[pair] = None
            else:
                out[pair] = POSITION if prob <= THRESHOLD else 0.0
        return out
