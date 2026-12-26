"""Regime-conditioned robust CVaR and drawdown control.

Paper: Bag, R. (2026), "Regime-Conditioned Tail-Risk and Drawdown Control in
Multi-Asset Portfolios", SSRN 7797560. doi:10.2139/ssrn.7797560

Rules (meta.json "rules"):
1. Rebalance at each month-end. Use daily simple returns of the eleven ETFs from
   all closes available to the function (up to about 700 sessions). If fewer than
   400 sessions have all three features below, hold nothing.
2. Daily features: (a) the natural log of SPY's 21-session return standard
   deviation times sqrt(252); (b) the natural log of the ratio of SPY's 5-session
   to 63-session return standard deviation; (c) the 63-session rolling
   correlation of SPY and IEF daily returns. Standardise each feature with its
   mean and standard deviation over all feature days available at the decision
   date.
3. Fit a three-state Gaussian hidden Markov model with diagonal covariances to
   these features by Baum-Welch, 30 iterations, variances floored at 0.05.
   Initialise by splitting the days into terciles of feature (a) for means and
   variances, with transition probabilities 0.95 on the diagonal and 0.025
   elsewhere and a uniform initial distribution. It is sticky: each
   transition-matrix update adds 1 pseudo-count to every cell and 20 more to each
   diagonal cell, then normalises the rows. Label the states calm, middle and
   stress by ascending mean of feature (a).
4. Regime forecast p = the forward-filtered state probabilities on the decision
   date multiplied by the transition matrix.
5. Scenarios are the joint daily return vectors of the eleven ETFs on the most
   recent 504 feature days (or all of them if fewer). Within state k, scenario t
   has probability c(t,k) = smoothed probability of state k on day t divided by
   the sum of those probabilities over the scenario days.
6. Robust CVaR at 95% for weights w: daily loss L(t) = minus the portfolio
   return; h_k(a) = sum over t of c(t,k) * max(L(t) - a, 0). The value is the
   minimum over a of [a + 20 * max over q of sum_k q_k h_k(a)], where q ranges
   over probability vectors with sum_k |q_k - p_k| <= 0.5. The inner maximum
   moves up to 0.25 of probability from the states with the lowest h_k to the
   state with the highest h_k.
7. CDaR at 95%: take the cumulative sum (not compounded) of the portfolio's daily
   returns over the scenario days, starting at 0. The drawdown on each day is the
   running maximum minus the current value. CDaR is the average of the largest 5%
   of these drawdowns (number of days rounded up).
8. Expected annual returns mu = 0.8 * mu_eq + 0.2 * mu_hist. mu_hist is 252
   times the mean daily return over the scenario days. mu_eq = 2.5 * S * w_ref,
   where S is the annualised sample covariance over the same days and w_ref is
   SPY 0.30, IWM 0.05, EFA 0.15, EEM 0.10, VNQ 0.05, IEF 0.10, TLT 0.05, LQD
   0.05, HYG 0.05, GLD 0.05, DBC 0.05.
9. Risk aversion lambda = p_calm * 1 + p_middle * 2 + p_stress * 4.
10. Choose w to maximise mu'w - lambda * RobustCVaR(w) - 0.1 * CDaR(w), subject
    to 0 <= w_i <= 0.30 and sum of w = 1.
11. Duration cap: if the latest 63-session SPY-IEF correlation is above 0,
    require w_IEF + w_TLT <= 0.20; otherwise require w_IEF + w_TLT <= 0.60.
12. Drawdown budget: hold the optimised w at constant daily weights over the last
    252 sessions, compound the returns (starting value 1), and let DD be the fall
    of the final value from its highest value in that path. The exposure
    multiplier is 1 if DD <= 0.05, falls linearly to 0.5 at DD = 0.15, and stays
    at 0.5 beyond that. The multiplier never goes below 0.5, so the portfolio
    cannot get stuck in cash.
13. Target weights are the multiplier times w. The rest is uninvested cash. The
    strategy is long-only and unleveraged.

Implementation notes
* lookback = 700 closes.
* Feature volatilities and the standardisation use sample standard deviations
  (ddof=1). Volatilities are floored at 1e-8 before taking logs. The HMM
  variances are the responsibility-weighted (maximum likelihood) variances.
* Forward-backward uses per-step scaling. A state with total responsibility
  below 1e-8 keeps its mean and variance; if its total over the scenario days is
  below 1e-8, its c(t,k) is uniform.
* The optimiser is projected subgradient ascent (500 iterations, step
  0.05/sqrt(i) along the normalised gradient), keeping the best feasible iterate.
  It solves the problem approximately. The CVaR minimisation over a is a
  golden-section search.
* CDaR averages the ceil(T/20) largest drawdowns, T = number of scenario days.
* "DD" is the relative fall, 1 - final value / highest value.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["SPY", "IWM", "EFA", "EEM", "VNQ", "IEF", "TLT", "LQD", "HYG", "GLD", "DBC"]
REFERENCE = np.array([0.30, 0.05, 0.15, 0.10, 0.05, 0.10, 0.05, 0.05, 0.05, 0.05, 0.05])
DURATION = [TICKERS.index("IEF"), TICKERS.index("TLT")]
OTHERS = [i for i in range(len(TICKERS)) if i not in DURATION]

MIN_FEATURE_DAYS = 400
SHORT_WINDOW = 5
VOL_WINDOW = 21
LONG_WINDOW = 63
FLOOR_STD = 1e-8

N_STATES = 3
EM_ITERATIONS = 30
VAR_FLOOR = 0.05
STAY_PROB = 0.95
PSEUDO_ALL = 1.0
PSEUDO_DIAG = 20.0

SCENARIO_DAYS = 504
CVAR_MULTIPLIER = 20.0
SHIFT_MASS = 0.25
SEARCH_STEPS = 40
CDAR_PENALTY = 0.1
EQ_WEIGHT = 0.8
RISK_PRICE = 2.5
RISK_AVERSION = np.array([1.0, 2.0, 4.0])

MAX_WEIGHT = 0.30
CAP_POSITIVE_CORR = 0.20
CAP_OTHERWISE = 0.60
OPT_ITERATIONS = 500
OPT_STEP = 0.05

DD_WINDOW = 252
DD_LOW = 0.05
DD_HIGH = 0.15
MIN_MULTIPLIER = 0.5


def _features(returns: pd.DataFrame) -> pd.DataFrame:
    spy = returns["SPY"]
    std_short = spy.rolling(SHORT_WINDOW).std().clip(lower=FLOOR_STD)
    std_month = spy.rolling(VOL_WINDOW).std().clip(lower=FLOOR_STD)
    std_long = spy.rolling(LONG_WINDOW).std().clip(lower=FLOOR_STD)
    table = pd.DataFrame(
        {
            "level": np.log(std_month * math.sqrt(252.0)),
            "ratio": np.log(std_short / std_long),
            "corr": spy.rolling(LONG_WINDOW).corr(returns["IEF"]),
        }
    )
    return table.replace([np.inf, -np.inf], np.nan).dropna()


def _forward_backward(
    x: np.ndarray,
    start: np.ndarray,
    trans: np.ndarray,
    means: np.ndarray,
    variances: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (filtered probabilities, smoothed probabilities, summed transitions)."""
    diff = x[:, None, :] - means[None, :, :]
    log_density = -0.5 * (np.log(2.0 * math.pi * variances) + diff ** 2 / variances).sum(axis=2)
    emit = np.exp(log_density) + 1e-300
    n = len(x)
    alpha = np.empty((n, N_STATES))
    beta = np.empty((n, N_STATES))
    scale = np.empty(n)
    current = start * emit[0]
    scale[0] = current.sum()
    alpha[0] = current / scale[0]
    for t in range(1, n):
        current = (alpha[t - 1] @ trans) * emit[t]
        scale[t] = current.sum()
        alpha[t] = current / scale[t]
    beta[n - 1] = 1.0
    for t in range(n - 2, -1, -1):
        beta[t] = trans @ (emit[t + 1] * beta[t + 1]) / scale[t + 1]
    gamma = alpha * beta
    gamma = gamma / gamma.sum(axis=1, keepdims=True)
    ahead = emit[1:] * beta[1:] / scale[1:, None]
    transitions = trans * (alpha[:-1].T @ ahead)
    return alpha, gamma, transitions


def _fit_hmm(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (next-day state forecast, smoothed probabilities), states calm to stress."""
    groups = np.array_split(np.argsort(x[:, 0], kind="stable"), N_STATES)
    means = np.array([x[g].mean(axis=0) for g in groups])
    variances = np.maximum(np.array([x[g].var(axis=0) for g in groups]), VAR_FLOOR)
    off_diagonal = (1.0 - STAY_PROB) / (N_STATES - 1)
    trans = np.full((N_STATES, N_STATES), off_diagonal)
    np.fill_diagonal(trans, STAY_PROB)
    start = np.full(N_STATES, 1.0 / N_STATES)

    for _ in range(EM_ITERATIONS):
        _, gamma, transitions = _forward_backward(x, start, trans, means, variances)
        counts = transitions + PSEUDO_ALL + PSEUDO_DIAG * np.eye(N_STATES)
        trans = counts / counts.sum(axis=1, keepdims=True)
        start = gamma[0]
        new_means = means.copy()
        new_variances = variances.copy()
        for k in range(N_STATES):
            total = gamma[:, k].sum()
            if total < 1e-8:
                continue
            new_means[k] = gamma[:, k] @ x / total
            new_variances[k] = gamma[:, k] @ (x - new_means[k]) ** 2 / total
        means = new_means
        variances = np.maximum(new_variances, VAR_FLOOR)

    alpha, gamma, _ = _forward_backward(x, start, trans, means, variances)
    order = np.argsort(means[:, 0], kind="stable")
    forecast = alpha[-1] @ trans
    return forecast[order], gamma[:, order]


def _worst_mixture(h: list[float], p: list[float]) -> list[float]:
    """Move up to SHIFT_MASS probability from the lowest-h states to the highest."""
    ranked = sorted(range(len(h)), key=lambda k: h[k])
    top = ranked[-1]
    q = list(p)
    budget = SHIFT_MASS
    for k in ranked[:-1]:
        moved = min(q[k], budget)
        q[k] -= moved
        q[top] += moved
        budget -= moved
    return q


def _robust_cvar(
    w: np.ndarray, r: np.ndarray, c: np.ndarray, p: list[float]
) -> tuple[float, np.ndarray]:
    """Robust CVaR of weights w and a subgradient with respect to w."""
    loss = -(r @ w)

    def objective(a: float) -> float:
        h = (np.maximum(loss - a, 0.0) @ c).tolist()
        q = _worst_mixture(h, p)
        return a + CVAR_MULTIPLIER * sum(qk * hk for qk, hk in zip(q, h))

    ratio = (math.sqrt(5.0) - 1.0) / 2.0
    low, high = float(loss.min()), float(loss.max())
    left = high - ratio * (high - low)
    right = low + ratio * (high - low)
    f_left, f_right = objective(left), objective(right)
    for _ in range(SEARCH_STEPS):
        if f_left <= f_right:
            high, right, f_right = right, left, f_left
            left = high - ratio * (high - low)
            f_left = objective(left)
        else:
            low, left, f_left = left, right, f_right
            right = low + ratio * (high - low)
            f_right = objective(right)
    a, value = (left, f_left) if f_left <= f_right else (right, f_right)

    q = _worst_mixture((np.maximum(loss - a, 0.0) @ c).tolist(), p)
    tail = loss > a
    day_weight = c[tail] @ np.array(q)
    gradient = -CVAR_MULTIPLIER * (day_weight @ r[tail])
    return value, gradient


def _cdar(w: np.ndarray, cum_assets: np.ndarray, count: int) -> tuple[float, np.ndarray]:
    """CDaR of weights w and a subgradient; cum_assets includes the initial zero row."""
    path = cum_assets @ w
    peak = np.maximum.accumulate(path)
    peak_index = np.maximum.accumulate(np.where(path >= peak, np.arange(len(path)), 0))
    drawdown = peak - path
    worst = np.argsort(-drawdown, kind="stable")[:count]
    gradient = -(cum_assets[worst] - cum_assets[peak_index[worst]]).mean(axis=0)
    return float(drawdown[worst].mean()), gradient


def _capped_simplex(v: np.ndarray, total: float) -> np.ndarray:
    """Euclidean projection onto {0 <= w <= MAX_WEIGHT, sum w = total}."""
    low = float(v.min()) - MAX_WEIGHT
    high = float(v.max())
    for _ in range(50):
        mid = 0.5 * (low + high)
        if np.minimum(np.maximum(v - mid, 0.0), MAX_WEIGHT).sum() > total:
            low = mid
        else:
            high = mid
    return np.minimum(np.maximum(v - 0.5 * (low + high), 0.0), MAX_WEIGHT)


def _project(v: np.ndarray, duration_cap: float) -> np.ndarray:
    w = _capped_simplex(v, 1.0)
    if w[DURATION].sum() <= duration_cap + 1e-12:
        return w
    w[DURATION] = _capped_simplex(v[DURATION], duration_cap)
    w[OTHERS] = _capped_simplex(v[OTHERS], 1.0 - duration_cap)
    return w


def _optimise(
    mu: np.ndarray,
    r: np.ndarray,
    c: np.ndarray,
    p: list[float],
    risk_aversion: float,
    duration_cap: float,
) -> np.ndarray:
    cum_assets = np.vstack([np.zeros(r.shape[1]), np.cumsum(r, axis=0)])
    count = (len(r) + 19) // 20

    def score(w: np.ndarray) -> tuple[float, np.ndarray]:
        cvar, cvar_gradient = _robust_cvar(w, r, c, p)
        cdar, cdar_gradient = _cdar(w, cum_assets, count)
        value = float(mu @ w) - risk_aversion * cvar - CDAR_PENALTY * cdar
        gradient = mu - risk_aversion * cvar_gradient - CDAR_PENALTY * cdar_gradient
        return value, gradient

    w = _project(np.full(len(mu), 1.0 / len(mu)), duration_cap)
    value, gradient = score(w)
    best_w, best_value = w, value
    for i in range(1, OPT_ITERATIONS + 1):
        norm = float(np.linalg.norm(gradient))
        if norm <= 0.0:
            break
        w = _project(w + OPT_STEP / math.sqrt(i) * gradient / norm, duration_cap)
        value, gradient = score(w)
        if value > best_value:
            best_w, best_value = w, value
    return best_w


def _exposure(w: np.ndarray, recent: np.ndarray) -> float:
    path = np.concatenate([[1.0], np.cumprod(1.0 + recent @ w)])
    drawdown = float(1.0 - path[-1] / path.max())
    if drawdown <= DD_LOW:
        return 1.0
    if drawdown >= DD_HIGH:
        return MIN_MULTIPLIER
    return 1.0 - (1.0 - MIN_MULTIPLIER) * (drawdown - DD_LOW) / (DD_HIGH - DD_LOW)


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "EFA", "EEM", "VNQ", "IEF", "TLT", "LQD", "HYG", "GLD", "DBC"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices[TICKERS].pct_change().dropna()
        features = _features(returns)
        if len(features) < MIN_FEATURE_DAYS:
            return {}

        spread = features.std()
        spread = spread.where(spread > 0.0, 1.0)
        x = ((features - features.mean()) / spread).to_numpy()
        forecast, smoothed = _fit_hmm(x)

        days = features.index[-SCENARIO_DAYS:]
        r = returns.loc[days].to_numpy()
        gamma = smoothed[-len(days):]
        totals = gamma.sum(axis=0)
        c = np.where(
            totals >= 1e-8,
            gamma / np.maximum(totals, 1e-8),
            1.0 / len(days),
        )

        mu_hist = 252.0 * r.mean(axis=0)
        covariance = 252.0 * np.cov(r, rowvar=False)
        mu_eq = RISK_PRICE * (covariance @ REFERENCE)
        mu = EQ_WEIGHT * mu_eq + (1.0 - EQ_WEIGHT) * mu_hist

        risk_aversion = float(forecast @ RISK_AVERSION)
        latest_corr = float(features["corr"].iloc[-1])
        duration_cap = CAP_POSITIVE_CORR if latest_corr > 0.0 else CAP_OTHERWISE

        w = _optimise(mu, r, c, forecast.tolist(), risk_aversion, duration_cap)
        multiplier = _exposure(w, returns.to_numpy()[-DD_WINDOW:])
        return {t: float(multiplier * w[i]) for i, t in enumerate(TICKERS)}
