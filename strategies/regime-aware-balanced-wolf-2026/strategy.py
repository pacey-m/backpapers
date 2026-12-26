"""Regime-aware balanced Nasdaq-gold allocation.

Paper: Wolf, L. (2026), "Regime-Aware Balanced Allocation a Defensive
Equity-Gold Strategy for Long-Horizon Investors Based on Volatility Scaling, A
Statistical Regime Filter and Gold Trend, 2010-2026", SSRN.
doi:10.2139/ssrn.7799980

Rules (meta.json "rules"):
1. Decide at the last session of each month. Use daily simple returns of the
   back-adjusted NQ=F and GC=F series up to and including that session.
2. For each market, estimate annualised volatility as the standard deviation of
   its last 60 daily returns times the square root of 252.
3. Each market's base weight (notional, as a fraction of NAV) is 0.10 divided by
   its annualised volatility, capped at 1.0.
4. Regime filter: fit a two-state Gaussian hidden Markov model (state-specific
   mean and variance) by Baum-Welch to the daily NQ=F returns in the available
   history window (the most recent returns, up to about 700; at least 500 are
   required). The stress state is the one with the larger variance.
5. Compute the filtered (forward-only) probability of the stress state on the
   decision date. If it is above 0.5, multiply the NQ=F base weight by 0.5;
   otherwise leave it unchanged.
6. Gold trend filter: build the GC=F price index from the back-adjusted series
   and compare its latest value with its simple average over the last 200
   sessions (including the latest). If it is below the average, multiply the
   GC=F base weight by 0.5; otherwise leave it unchanged.
7. Hold the two resulting long weights until the next month-end. There are no
   short positions and the two weights are not renormalised. Before enough
   history exists, hold nothing.
8. The strategy is always long both markets and is never fully out; only the
   size of each position changes.

Implementation notes
* lookback = 701 sessions, which gives at most 700 daily returns for the HMM.
* Missing returns are dropped for each market separately.
* "Enough history" is judged per market: NQ=F needs 60 returns for volatility
  and 500 for the HMM; GC=F needs 60 returns and 200 prices. A market without
  them (or with no positive volatility estimate) gets weight 0.
* Volatility is the sample standard deviation (ddof = 1).
* HMM: scaled forward-backward Baum-Welch, re-fitted at every decision with a
  deterministic start: both means equal to the sample mean, variances 0.5x and
  2.5x the sample variance, transition diagonal 0.95, initial probabilities
  0.5/0.5. At most 100 iterations, stopping when the log-likelihood gain is
  below 1e-6. Variances and densities have small floors.
* The GC=F back-adjusted prices are used directly as the price index.
* The engine's forced initial decision need not be a month-end; the same rules
  apply to the data available then.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITY = "NQ=F"
GOLD = "GC=F"

VOL_WINDOW = 60
TARGET_VOL = 0.10
MAX_WEIGHT = 1.0
ANNUALISATION = 252.0

HMM_MAX_RETURNS = 700
HMM_MIN_RETURNS = 500
HMM_MAX_ITER = 100
HMM_TOL = 1e-6
VARIANCE_FLOOR = 1e-8
DENSITY_FLOOR = 1e-300
STRESS_THRESHOLD = 0.5

GOLD_SMA = 200
CUT = 0.5


def _densities(x: np.ndarray, means: np.ndarray, variances: np.ndarray) -> np.ndarray:
    """Gaussian density of each observation (rows) in each state (columns)."""
    z2 = (x[:, None] - means) ** 2 / variances
    dens = np.exp(-0.5 * z2) / np.sqrt(2.0 * math.pi * variances)
    return np.maximum(dens, DENSITY_FLOOR)


def _forward(
    dens: np.ndarray, trans: np.ndarray, start: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Scaled forward pass: filtered state probabilities and scale factors."""
    (a00, a01), (a10, a11) = trans.tolist()
    p0, p1 = start.tolist()
    alpha = []
    scale = []
    for i, (d0, d1) in enumerate(dens.tolist()):
        if i > 0:
            p0, p1 = p0 * a00 + p1 * a10, p0 * a01 + p1 * a11
        p0 *= d0
        p1 *= d1
        total = p0 + p1
        p0 /= total
        p1 /= total
        alpha.append((p0, p1))
        scale.append(total)
    return np.array(alpha), np.array(scale)


def _backward(dens: np.ndarray, trans: np.ndarray, scale: np.ndarray) -> np.ndarray:
    """Scaled backward pass, using the forward pass's scale factors."""
    (a00, a01), (a10, a11) = trans.tolist()
    d = dens.tolist()
    c = scale.tolist()
    n = len(c)
    beta = [(1.0, 1.0)] * n
    b0, b1 = 1.0, 1.0
    for i in range(n - 2, -1, -1):
        u0 = d[i + 1][0] * b0 / c[i + 1]
        u1 = d[i + 1][1] * b1 / c[i + 1]
        b0, b1 = a00 * u0 + a01 * u1, a10 * u0 + a11 * u1
        beta[i] = (b0, b1)
    return np.array(beta)


def _stress_probability(x: np.ndarray) -> float:
    """Fit the two-state HMM to ``x``; filtered stress probability at the end."""
    sample_var = max(float(x.var()), VARIANCE_FLOOR)
    means = np.full(2, float(x.mean()))
    variances = np.maximum(np.array([0.5, 2.5]) * sample_var, VARIANCE_FLOOR)
    trans = np.array([[0.95, 0.05], [0.05, 0.95]])
    start = np.array([0.5, 0.5])

    previous = -math.inf
    for _ in range(HMM_MAX_ITER):
        dens = _densities(x, means, variances)
        alpha, scale = _forward(dens, trans, start)
        loglik = float(np.log(scale).sum())
        if loglik - previous < HMM_TOL:
            break
        previous = loglik

        beta = _backward(dens, trans, scale)
        gamma = alpha * beta
        gamma = gamma / gamma.sum(axis=1, keepdims=True)
        xi_sum = trans * (alpha[:-1].T @ (dens[1:] * beta[1:] / scale[1:, None]))

        start = gamma[0]
        trans = xi_sum / np.maximum(xi_sum.sum(axis=1, keepdims=True), DENSITY_FLOOR)
        weight = np.maximum(gamma.sum(axis=0), DENSITY_FLOOR)
        means = (gamma * x[:, None]).sum(axis=0) / weight
        variances = (gamma * (x[:, None] - means) ** 2).sum(axis=0) / weight
        variances = np.maximum(variances, VARIANCE_FLOOR)

    alpha, _ = _forward(_densities(x, means, variances), trans, start)
    stress = int(np.argmax(variances))
    return float(alpha[-1, stress])


def _base_weight(returns: pd.Series) -> float:
    """Volatility-scaled long weight; 0 without enough history."""
    if len(returns) < VOL_WINDOW:
        return 0.0
    vol = float(returns.iloc[-VOL_WINDOW:].std()) * math.sqrt(ANNUALISATION)
    if not math.isfinite(vol) or vol <= 0.0:
        return 0.0
    return min(TARGET_VOL / vol, MAX_WEIGHT)


class Strategy(BaseStrategy):
    universe = ["NQ=F", "GC=F"]
    rebalance = "M"
    lookback = HMM_MAX_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        equity_returns = prices[EQUITY].pct_change().dropna()
        equity_weight = 0.0
        if len(equity_returns) >= HMM_MIN_RETURNS:
            equity_weight = _base_weight(equity_returns)
            window = equity_returns.iloc[-HMM_MAX_RETURNS:].to_numpy(dtype=float)
            if _stress_probability(window) > STRESS_THRESHOLD:
                equity_weight *= CUT

        gold_prices = prices[GOLD].dropna()
        gold_returns = prices[GOLD].pct_change().dropna()
        gold_weight = 0.0
        if len(gold_prices) >= GOLD_SMA:
            gold_weight = _base_weight(gold_returns)
            average = float(gold_prices.iloc[-GOLD_SMA:].mean())
            if float(gold_prices.iloc[-1]) < average:
                gold_weight *= CUT

        return {EQUITY: float(equity_weight), GOLD: float(gold_weight)}
