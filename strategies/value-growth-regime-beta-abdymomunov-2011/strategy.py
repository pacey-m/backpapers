"""Value minus growth, hedged with volatility-regime betas.

Paper: Abdymomunov, A. and Morley, J. (2011), "Time variation of CAPM betas
across market volatility regimes", Applied Financial Economics.
doi:10.1080/09603107.2011.577010

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using only data up to and
   including that day.
2. Build weekly simple returns for SPY (the market, m) and IWD and IWF from the
   last adjusted close of each calendar week in the available history (up to
   about 700 sessions). The week containing the decision date ends at the
   decision date's close. The spread return is s = IWD return minus IWF return.
   Raw returns are used, with no risk-free rate subtracted.
3. Require at least 104 weekly returns; with fewer, hold nothing.
4. Fit a two-state Markov-switching model jointly to m and s by maximum
   likelihood (EM with the Hamilton filter and Kim smoother) on all available
   weekly returns. In state k, m_t is normal with mean mu_k and variance v_k,
   and s_t = alpha + beta_k * m_t + e_t, where e_t is normal with mean zero and
   variance q_k and independent of the market shock. alpha is the same in both
   states. The state follows a first-order Markov chain with a constant 2x2
   transition matrix.
5. The high-volatility state is the one with the larger fitted market variance
   v_k.
6. Take the filtered state probabilities at the last observation and multiply
   them by the transition matrix to get the predicted probabilities for the
   next week, p_low and p_high.
7. The hedge beta is b = p_low * beta_low + p_high * beta_high.
8. If the fit fails (non-finite values, or either state has a total smoothed
   probability below 10 weeks), set b to the ordinary least squares slope of s
   on m over the same weekly returns.
9. Target weights: IWD = +0.75, IWF = -0.75, SPY = -0.75 * b.
10. If the sum of absolute weights exceeds 2, scale all three weights down
    proportionally so that it equals 2. Remaining capital stays in cash and
    earns nothing. The spread is always long value and short growth; there is no
    timing of its direction.

Implementation notes
* Calendar weeks end on Friday ("W-FRI"). The last row of each week is taken,
  and weeks with a missing price are dropped before returns are computed.
* EM starts from the OLS fit of s on m: a calm state (v = 0.36 var(m),
  q = 0.7 q0) and a turbulent state (v = 2.56 var(m), q = 1.5 q0), both with
  mean(m) and the OLS beta; transition matrix [[0.95, 0.05], [0.10, 0.90]] and
  its stationary distribution as the initial distribution.
* At most 200 iterations; stop when the log-likelihood improves by less than
  1e-6. v_k is floored at 0.05 var(m) and q_k at 0.05 q0.
* alpha, beta_0 and beta_1 are solved jointly by weighted least squares with
  weights gamma / q_k, using the previous q_k.
* Variances are maximum-likelihood (population) moments.
* The 10-week test is applied to the final fitted model.
* If the market or OLS residual variance is zero, the model is not defined and
  nothing is held.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_WEEKS = 104
MAX_ITER = 200
TOL = 1e-6
MIN_STATE_WEEKS = 10.0
LEG = 0.75
MAX_GROSS = 2.0
V_START = (0.36, 2.56)
Q_START = (0.7, 1.5)
V_FLOOR = 0.05
Q_FLOOR = 0.05
TRANS_START = ((0.95, 0.05), (0.10, 0.90))
INIT_START = (2.0 / 3.0, 1.0 / 3.0)  # stationary distribution of TRANS_START


def _filter_smooth(
    log_dens: np.ndarray, trans: np.ndarray, init: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float] | None:
    """Hamilton filter and Kim smoother.

    Returns (filtered, smoothed, summed pairwise probabilities, log-likelihood),
    or None if a step is numerically invalid.
    """
    n = log_dens.shape[0]
    offset = log_dens.max(axis=1)
    dens = np.exp(log_dens - offset[:, None])
    filtered = np.zeros((n, 2))
    predicted = np.zeros((n, 2))
    loglik = 0.0
    prior = init
    for t in range(n):
        predicted[t] = prior
        joint = prior * dens[t]
        total = float(joint.sum())
        if not math.isfinite(total) or total <= 0.0:
            return None
        filtered[t] = joint / total
        loglik += math.log(total) + float(offset[t])
        prior = filtered[t] @ trans

    smoothed = np.zeros((n, 2))
    smoothed[-1] = filtered[-1]
    pair_sum = np.zeros((2, 2))
    for t in range(n - 2, -1, -1):
        ratio = smoothed[t + 1] / np.maximum(predicted[t + 1], 1e-300)
        pair = filtered[t][:, None] * trans * ratio[None, :]
        smoothed[t] = pair.sum(axis=1)
        pair_sum += pair
    return filtered, smoothed, pair_sum, loglik


def _regime_beta(
    m: np.ndarray, s: np.ndarray, var_m: float, a0: float, b0: float, q0: float
) -> float | None:
    """Predicted hedge beta from the two-state model, or None if the fit fails."""
    mu = np.full(2, float(m.mean()))
    v = np.array(V_START) * var_m
    alpha = a0
    beta = np.full(2, b0)
    q = np.array(Q_START) * q0
    trans = np.array(TRANS_START)
    init = np.array(INIT_START)
    previous = -math.inf

    for iteration in range(MAX_ITER + 1):
        # E-step: joint log density of (m, s) in each state.
        resid = s[:, None] - alpha - m[:, None] * beta
        log_dens = (
            -0.5 * (np.log(2.0 * math.pi * v) + (m[:, None] - mu) ** 2 / v)
            - 0.5 * (np.log(2.0 * math.pi * q) + resid ** 2 / q)
        )
        result = _filter_smooth(log_dens, trans, init)
        if result is None:
            return None
        filtered, smoothed, pair_sum, loglik = result
        if not math.isfinite(loglik):
            return None
        if loglik - previous < TOL or iteration == MAX_ITER:
            break
        previous = loglik

        # M-step.
        n_k = smoothed.sum(axis=0)
        row_sum = pair_sum.sum(axis=1)
        if not (np.all(n_k > 1e-12) and np.all(row_sum > 1e-12)):
            return None
        mu = (smoothed * m[:, None]).sum(axis=0) / n_k
        v = (smoothed * (m[:, None] - mu) ** 2).sum(axis=0) / n_k
        v = np.maximum(v, V_FLOOR * var_m)

        w = smoothed / q
        w_sum = w.sum(axis=0)
        wm = (w * m[:, None]).sum(axis=0)
        wmm = (w * m[:, None] ** 2).sum(axis=0)
        lhs = np.array([
            [w_sum.sum(), wm[0], wm[1]],
            [wm[0], wmm[0], 0.0],
            [wm[1], 0.0, wmm[1]],
        ])
        wms = (w * (m * s)[:, None]).sum(axis=0)
        rhs = np.array([(w.sum(axis=1) * s).sum(), wms[0], wms[1]])
        try:
            coef = np.linalg.solve(lhs, rhs)
        except np.linalg.LinAlgError:
            return None
        if not np.all(np.isfinite(coef)):
            return None
        alpha = float(coef[0])
        beta = coef[1:]

        resid = s[:, None] - alpha - m[:, None] * beta
        q = (smoothed * resid ** 2).sum(axis=0) / n_k
        q = np.maximum(q, Q_FLOOR * q0)

        trans = pair_sum / row_sum[:, None]
        init = smoothed[0] / smoothed[0].sum()

    if not all(np.all(np.isfinite(x)) for x in (mu, v, beta, q, trans, filtered, smoothed)):
        return None
    if not math.isfinite(alpha) or float(smoothed.sum(axis=0).min()) < MIN_STATE_WEEKS:
        return None

    high = int(np.argmax(v))
    low = 1 - high
    p_next = filtered[-1] @ trans
    b = float(p_next[low] * beta[low] + p_next[high] * beta[high])
    return b if math.isfinite(b) else None


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF", "SPY"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"IWD": 0.0, "IWF": 0.0, "SPY": 0.0}

        weekly = prices.groupby(prices.index.to_period("W-FRI")).tail(1).dropna()
        returns = weekly.pct_change().iloc[1:].dropna()
        if len(returns) < MIN_WEEKS:
            return flat

        m = np.asarray(returns["SPY"], dtype=float)
        s = np.asarray(returns["IWD"] - returns["IWF"], dtype=float)

        var_m = float(m.var())
        if not var_m > 0.0:
            return flat
        ols_beta = float(((m - m.mean()) * (s - s.mean())).mean()) / var_m
        ols_alpha = float(s.mean()) - ols_beta * float(m.mean())
        ols_q = float(((s - ols_alpha - ols_beta * m) ** 2).mean())
        if not ols_q > 0.0:
            return flat

        b = _regime_beta(m, s, var_m, ols_alpha, ols_beta, ols_q)
        if b is None:
            b = ols_beta

        target = {"IWD": LEG, "IWF": -LEG, "SPY": -LEG * b}
        gross = sum(abs(x) for x in target.values())
        if gross > MAX_GROSS:
            target = {t: x * MAX_GROSS / gross for t, x in target.items()}
        return {t: float(x) for t, x in target.items()}
