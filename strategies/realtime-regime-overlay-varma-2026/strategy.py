"""Real-time two-regime equity overlay (calm = index, turbulent = cash).

Paper: Varma, S. (2026), "Stable Parameters, Delayed Trades, Inflated
Backtests: The Role of Hindsight Regime Labels", The Journal of Portfolio
Management. doi:10.3905/jpm.2026.101

Rules (meta.json "rules"):
1. Portfolio structure: the portfolio has five equal slices of 20% of NAV, one
   per ETF (SPY, QQQ, EWG, EWJ, EWU).
2. Rebalance schedule: rebalance daily.
3. Input data: on each decision date, for each ETF, take the last 500 daily log
   returns of adjusted closes, ending with the return into the decision date's
   close.
4. Model: fit a two-state Gaussian hidden Markov model to these returns using
   Baum-Welch (EM). Each state has its own mean and variance, and there is a
   2x2 transition matrix.
5. Initialisation (deterministic): state means 0; state variances 0.5x and 2x
   the sample variance; transition probabilities 0.98 to stay and 0.02 to
   switch; initial state probabilities 0.5/0.5.
6. Estimation settings: run EM for at most 100 iterations or until the
   log-likelihood improves by less than 1e-6. Floor each variance at 1e-8.
7. Labelling the turbulent state: the state with the larger fitted variance is
   the turbulent state.
8. Signal: using the forward (filtering) recursion only, with no smoothing,
   compute the probability that the last day in the window (the decision date)
   is in the turbulent state.
9. Position: if that filtered turbulent probability is above 0.5, set the ETF's
   weight to 0 and leave its slice in cash, which earns nothing. Otherwise set
   the ETF's weight to 0.20.
10. Sizing: there is no leverage and no shorting. Gross exposure is between 0
    and 1.
11. Execution: trades execute at the next session's close, so the label uses
    only data available on the decision date.

Implementation notes
* lookback = 501 sessions gives 500 log returns. NaN returns are dropped. With
  fewer than 500 returns all available ones are used; with fewer than 250 the
  ETF's weight is 0.
* Baum-Welch uses the scaled forward-backward recursions; emission densities are
  computed in log space and rescaled per day (the rescaling constants are added
  back into the log-likelihood) so extreme returns cannot underflow. The
  convergence test is on the absolute log-likelihood improvement between EM
  iterations. A state whose total responsibility is ~0 keeps a floored weight
  sum to avoid division by zero. Variances are floored at 1e-8 at every M-step.
* The final signal is the scaled forward (filtering) recursion run with the
  fitted parameters; no backward/smoothing pass is used for it. If both fitted
  variances are exactly equal, state 0 is labelled turbulent (argmax tie rule).
* Churn: the target is compared with the set of ETFs currently held
  (ctx.holdings). If no slice changes state, return None (no trade, holdings
  drift). If any slice flips, the full target is returned, so every held ETF is
  reset to exactly 0.20 and every other ETF to 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["SPY", "QQQ", "EWG", "EWJ", "EWU"]
SLICE = 0.20
WINDOW = 500
MIN_RETURNS = 250
MAX_ITER = 100
TOL = 1e-6
VAR_FLOOR = 1e-8
P_STAY = 0.98
THRESHOLD = 0.5


def _scaled_emissions(x: np.ndarray, mu: np.ndarray, var: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Gaussian densities B[t, k] rescaled by exp(-m[t]); returns (B_scaled, m)."""
    log_b = -0.5 * ((x[:, None] - mu[None, :]) ** 2 / var[None, :]
                    + np.log(2.0 * math.pi * var)[None, :])
    m = log_b.max(axis=1)
    return np.exp(log_b - m[:, None]), m


def _forward(b: np.ndarray, a: np.ndarray, pi: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Scaled forward recursion: normalised alphas and scaling constants."""
    n = b.shape[0]
    alpha = np.empty_like(b)
    c = np.empty(n)
    prev = pi
    for t in range(n):
        v = (prev if t == 0 else prev @ a) * b[t]
        s = v.sum()
        if not (s > 0.0 and math.isfinite(s)):
            v = np.full(2, 0.5)
            s = 1e-300
        alpha[t] = v / s if s > 1e-300 else v
        c[t] = s
        prev = alpha[t]
    return alpha, c


def _turbulent_probability(x: np.ndarray) -> float:
    """Fit a 2-state Gaussian HMM by Baum-Welch; return filtered P(turbulent) at the end."""
    v0 = max(float(np.var(x)), VAR_FLOOR)
    mu = np.zeros(2)
    var = np.maximum(np.array([0.5 * v0, 2.0 * v0]), VAR_FLOOR)
    a = np.array([[P_STAY, 1.0 - P_STAY], [1.0 - P_STAY, P_STAY]])
    pi = np.array([0.5, 0.5])

    prev_ll = -math.inf
    for _ in range(MAX_ITER):
        # E-step (scaled forward-backward)
        b, m = _scaled_emissions(x, mu, var)
        alpha, c = _forward(b, a, pi)
        ll = float(np.log(c).sum() + m.sum())
        if ll - prev_ll < TOL:
            break
        prev_ll = ll
        n = len(x)
        beta = np.ones_like(b)
        for t in range(n - 2, -1, -1):
            beta[t] = a @ (b[t + 1] * beta[t + 1]) / c[t + 1]
        gamma = alpha * beta
        gamma = gamma / gamma.sum(axis=1, keepdims=True)
        xi_sum = a * (alpha[:-1].T @ (b[1:] * beta[1:] / c[1:, None]))

        # M-step
        pi = gamma[0]
        row = xi_sum.sum(axis=1, keepdims=True)
        a = np.where(row > 0.0, xi_sum / np.where(row > 0.0, row, 1.0), a)
        g = np.maximum(gamma.sum(axis=0), 1e-300)
        mu = (gamma.T @ x) / g
        var = np.maximum((gamma * (x[:, None] - mu[None, :]) ** 2).sum(axis=0) / g, VAR_FLOOR)

    # Filtering only (no smoothing) with the fitted parameters
    b, _ = _scaled_emissions(x, mu, var)
    alpha, _ = _forward(b, a, pi)
    turbulent = int(np.argmax(var))
    return float(alpha[-1, turbulent])


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "D"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target: dict[str, float] = {}
        for t in self.universe:
            px = prices[t].dropna()
            px = px[px > 0.0]
            rets = np.log(px).diff().dropna().to_numpy(dtype=float)[-WINDOW:]
            rets = rets[np.isfinite(rets)]
            if len(rets) < MIN_RETURNS:
                target[t] = 0.0
                continue
            p_turb = _turbulent_probability(rets)
            target[t] = 0.0 if (not math.isfinite(p_turb) or p_turb > THRESHOLD) else SLICE

        wanted = {t for t, w in target.items() if w > 0.0}
        held = {t for t, w in ctx.holdings.items() if w != 0.0}
        if wanted == held:
            return None
        return target
