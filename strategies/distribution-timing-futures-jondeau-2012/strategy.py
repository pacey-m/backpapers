"""Four-moment distribution timing across five futures markets.

Paper: Jondeau, E. and Rockinger, M. (2012), "On the Importance of Time
Variability in Higher Moments for Asset Allocation", Journal of Financial
Econometrics 10(1), 84-111. doi:10.1093/jjfinec/nbr006
(An extension to Treasury, gold, crude oil, corn and yen futures.)

Rules (meta.json "rules"):
1. Decide on the last session of each week. Take the last close of each week for
   ZN=F, GC=F, CL=F, ZC=F and 6J=F within the available price history (about 140
   weeks) and compute simple weekly returns. Keep only weeks where all five have
   a return. With fewer than 104 weekly returns, hold no position.
2. Expected returns: for each future, fit an ordinary least squares regression
   over the window of its weekly return on a constant, its own previous-week
   return and the previous-week return of ZN=F. For ZN=F itself the regressors
   are only a constant and its own previous-week return. The forecast for next
   week uses the latest week's returns. Keep the regression residuals.
3. Volatility: for each future, run an exponentially weighted variance on its
   residuals, h(t+1) = 0.94 h(t) + 0.06 e(t)^2, starting from the sample
   variance of all its residuals in the window. Divide each residual e(t) by the
   square root of h(t), the variance known before that week, to get standardised
   residuals z(t).
4. Correlation: run Q(t+1) = 0.97 Q(t) + 0.03 z(t) z(t)', starting from the
   sample second-moment matrix of z. R(t) is Q(t) rescaled to have ones on the
   diagonal. For each past week compute u(t) = L(t)^-1 z(t), where L(t) is the
   Cholesky factor of R(t).
5. Scenarios for next week: give past week t a probability proportional to
   0.5^(age/52), where age is the number of weeks before the latest one
   (latest = 0), and normalise the probabilities to sum to one. Subtract the
   probability-weighted mean from u. Each scenario return vector is
   x(t) = forecast mean + D L u(t), where D is the diagonal matrix of next-week
   volatility forecasts and L is the Cholesky factor of next week's correlation
   forecast R(T+1).
6. Weights: with portfolio return p = w'x and risk aversion g = 10, choose w to
   maximise the probability-weighted average over scenarios of
   p - (g/2) p^2 + (g(g+1)/6) p^3 - (g(g+1)(g+2)/24) p^4.
7. Constraints: each weight lies between -1 and +1 and the sum of absolute
   weights is at most 2. No requirement that weights sum to any value.
8. Hold the weights until the next weekly decision.

Implementation notes
* lookback = 680 sessions, about 140 weeks. Weeks run Monday to Sunday. (The
  engine's one forced initial decision is not a week-end; there the latest close
  stands in for that week's close.)
* "Previous week" is the previous kept observation, so the regressions use
  t = 2..T. Residuals, h, Q and the scenarios cover those same observations.
* The sample variance uses ddof = 1. Q starts from z'z / n. 1e-8 is added to the
  diagonal of R only if the Cholesky factorisation fails.
* The objective is concave, so the maximum is unique. It is found by accelerated
  projected gradient ascent with backtracking, starting at w = 0. The projection
  onto the position and gross limits is exact.
* A non-finite input or a zero residual variance gives all-zero weights.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PREDICTOR = "ZN=F"
MIN_WEEKS = 104
VOL_DECAY = 0.94
CORR_DECAY = 0.97
HALF_LIFE = 52.0
RISK_AVERSION = 10.0
MAX_POSITION = 1.0
MAX_GROSS = 2.0
RIDGE = 1e-8
TOLERANCE = 1e-8
MAX_ITER = 5000
MIN_STEP = 1e-6


def _cholesky(q: np.ndarray) -> np.ndarray:
    """Cholesky factor of the correlation matrix implied by ``q``."""
    scale = np.sqrt(np.diag(q))
    corr = q / np.outer(scale, scale)
    try:
        return np.linalg.cholesky(corr)
    except np.linalg.LinAlgError:
        return np.linalg.cholesky(corr + RIDGE * np.eye(len(corr)))


def _project(v: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {|w_i| <= MAX_POSITION, sum|w| <= MAX_GROSS}."""
    size = np.abs(v)
    tau = 0.0
    if np.minimum(size, MAX_POSITION).sum() > MAX_GROSS:
        # The gross exposure is piecewise linear and falling in tau.
        knots = np.sort(np.concatenate(([0.0], size, size - MAX_POSITION)))
        knots = knots[knots >= 0.0]
        totals = np.clip(size[None, :] - knots[:, None], 0.0, MAX_POSITION).sum(axis=1)
        tau = float(np.interp(MAX_GROSS, totals[::-1], knots[::-1]))
    return np.sign(v) * np.clip(size - tau, 0.0, MAX_POSITION)


def _gradient(x: np.ndarray, prob: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Gradient of the expected fourth-order CRRA utility."""
    g = RISK_AVERSION
    p = x @ w
    marginal = (
        1.0
        - g * p
        + g * (g + 1.0) / 2.0 * p ** 2
        - g * (g + 1.0) * (g + 2.0) / 6.0 * p ** 3
    )
    return x.T @ (prob * marginal)


def _optimise(x: np.ndarray, prob: np.ndarray) -> np.ndarray:
    """Accelerated projected gradient ascent with backtracking."""
    second_moment = x.T @ (x * prob[:, None])
    largest = float(np.linalg.eigvalsh(second_moment)[-1])
    step = 1.0 / (2.0 * RISK_AVERSION * largest)
    w = np.zeros(x.shape[1])
    y = w
    momentum = 1.0
    for _ in range(MAX_ITER):
        grad_y = _gradient(x, prob, y)
        step *= 1.1
        while True:
            w_new = _project(y + step * grad_y)
            move = w_new - y
            curvature = float((grad_y - _gradient(x, prob, w_new)) @ move)
            if curvature <= float(move @ move) / (2.0 * step) or step < MIN_STEP:
                break
            step *= 0.5
        if float(np.max(np.abs(move))) < TOLERANCE:
            return w_new
        if float((y - w_new) @ (w_new - w)) > 0.0:
            momentum = 1.0
            y = w_new
        else:
            next_momentum = 0.5 * (1.0 + math.sqrt(1.0 + 4.0 * momentum ** 2))
            y = w_new + (momentum - 1.0) / next_momentum * (w_new - w)
            momentum = next_momentum
        w = w_new
    return w


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F", "ZC=F", "6J=F"]
    rebalance = "W"
    lookback = 680

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        closes = prices[self.universe]
        weekly = closes.groupby(closes.index.to_period("W")).last()
        returns = (weekly / weekly.shift(1) - 1.0).dropna()
        if len(returns) < MIN_WEEKS:
            return flat
        r = returns.to_numpy(dtype=float)
        if not np.isfinite(r).all():
            return flat

        # Expected returns: one-lag regressions.
        lead = self.universe.index(PREDICTOR)
        n_obs, n_assets = len(r) - 1, r.shape[1]
        mean = np.zeros(n_assets)
        resid = np.zeros((n_obs, n_assets))
        for i in range(n_assets):
            lags = [i] if i == lead else [i, lead]
            design = np.column_stack([np.ones(n_obs), r[:-1, lags]])
            target = r[1:, i]
            beta = np.linalg.lstsq(design, target, rcond=None)[0]
            resid[:, i] = target - design @ beta
            mean[i] = beta[0] + beta[1:] @ r[-1, lags]

        # Exponentially weighted volatilities.
        h = resid.var(axis=0, ddof=1)
        if not (np.isfinite(h).all() and (h > 0.0).all()):
            return flat
        z = np.zeros_like(resid)
        for k in range(n_obs):
            z[k] = resid[k] / np.sqrt(h)
            h = VOL_DECAY * h + (1.0 - VOL_DECAY) * resid[k] ** 2

        # Exponentially weighted correlations and decorrelated shocks.
        q = z.T @ z / n_obs
        u = np.zeros_like(z)
        for k in range(n_obs):
            u[k] = np.linalg.solve(_cholesky(q), z[k])
            q = CORR_DECAY * q + (1.0 - CORR_DECAY) * np.outer(z[k], z[k])

        # Recency-weighted scenarios for next week.
        age = np.arange(n_obs - 1, -1, -1, dtype=float)
        prob = 0.5 ** (age / HALF_LIFE)
        prob = prob / prob.sum()
        shocks = u - prob @ u
        scenarios = mean + (shocks @ _cholesky(q).T) * np.sqrt(h)
        if not np.isfinite(scenarios).all():
            return flat

        w = _optimise(scenarios, prob)
        if not np.isfinite(w).all():
            return flat
        gross = float(np.abs(w).sum())
        limit = MAX_GROSS - 1e-12
        if gross > limit:
            w = w * (limit / gross)
        return {t: float(w[i]) for i, t in enumerate(self.universe)}
