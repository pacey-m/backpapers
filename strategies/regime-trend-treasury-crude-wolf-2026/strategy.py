"""Regime-filtered Treasuries and trend-filtered crude at target volatility.

Paper: Wolf, L. (2026), "Regime-Aware Balanced Allocation a Defensive Equity-Gold
Strategy for Long-Horizon Investors Based on Volatility Scaling, A Statistical
Regime Filter and Gold Trend, 2010-2026", SSRN. doi:10.2139/ssrn.7799980

Rules (meta.json "rules"):
1. Rebalance at the close of the last session of each month. The portfolio has
   two long-only legs, ZN=F (10-year T-note) and CL=F (WTI crude oil), both
   computed from daily simple returns of the back-adjusted futures prices up to
   and including the decision date.
2. Volatility scaling: for each leg, realised volatility is the sample standard
   deviation of the last 60 daily returns times the square root of 252. The base
   weight is 0.10 divided by that volatility, capped at 1.5 of NAV.
3. Treasury regime filter: at each decision date, fit a two-state Gaussian
   hidden Markov model (each state has its own mean and variance) by
   expectation-maximisation (Baum-Welch) to the most recent daily returns of
   ZN=F, using up to 700 returns and at least 500. The stress state is the one
   with the larger variance.
4. If the filtered probability of the stress state on the decision date (using
   data up to that date only) is above 0.5, multiply the ZN=F base weight by
   0.5; otherwise keep it unchanged.
5. Crude trend filter: if the latest CL=F price is below the simple average of
   its last 200 daily prices (including the decision date), multiply the CL=F
   base weight by 0.5; otherwise keep it unchanged.
6. If the two weights sum to more than 2, scale both down proportionally so that
   they sum to 2.
7. The weights are notional futures exposure. There are no short positions, and
   exposure removed by a filter is not moved to the other leg. Both legs are
   always held, at full or half size.
8. A leg without enough history for its volatility or filter calculation gets a
   weight of zero.

Implementation notes
* Missing prices are dropped before returns are computed, and non-finite returns
  are skipped. A leg whose volatility is zero or not finite gets weight 0.
* The HMM is fitted to returns multiplied by 100, from a fixed start (no
  randomness): both means at the sample mean, variances at 0.5x and 2x the sample
  variance, transition matrix [[0.98, 0.02], [0.02, 0.98]], initial
  probabilities [0.5, 0.5]. Scaled forward-backward EM runs for at most 100
  iterations and stops when the log-likelihood improves by less than 1e-6.
  Variances are floored at 1e-4 times the sample variance.
* The filtered probability is the last scaled forward probability of the
  larger-variance state under the fitted parameters.
* lookback = 701 prices gives the 700 returns used by the HMM.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BOND = "ZN=F"
CRUDE = "CL=F"

VOL_WINDOW = 60
ANNUALISATION = 252.0
TARGET_VOL = 0.10
MAX_LEG_WEIGHT = 1.5
MAX_GROSS = 2.0

HMM_MAX_RETURNS = 700
HMM_MIN_RETURNS = 500
HMM_SCALE = 100.0
HMM_MAX_ITER = 100
HMM_TOL = 1e-6
HMM_VAR_FLOOR = 1e-4
STRESS_THRESHOLD = 0.5

TREND_WINDOW = 200
FILTER_MULTIPLIER = 0.5

TINY = 1e-300


def _returns(price: pd.Series) -> pd.Series:
    """Finite daily simple returns of the non-missing prices."""
    daily = price.dropna().pct_change()
    return daily[np.isfinite(daily)]


def _base_weight(returns: pd.Series) -> float:
    """Volatility-scaled weight, capped; 0 if it cannot be computed."""
    if len(returns) < VOL_WINDOW:
        return 0.0
    vol = float(returns.iloc[-VOL_WINDOW:].std(ddof=1)) * math.sqrt(ANNUALISATION)
    if not math.isfinite(vol) or vol <= 0.0:
        return 0.0
    return min(TARGET_VOL / vol, MAX_LEG_WEIGHT)


def _densities(x: np.ndarray, mean: np.ndarray, var: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Gaussian densities per state, each row divided by its largest (for stability)."""
    log_dens = -0.5 * (np.log(2.0 * math.pi * var) + (x[:, None] - mean) ** 2 / var)
    shift = log_dens.max(axis=1)
    return np.exp(log_dens - shift[:, None]), shift


def _forward(dens: np.ndarray, trans: np.ndarray, start: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Scaled forward probabilities and their scaling factors."""
    (a00, a01), (a10, a11) = trans.tolist()
    p0, p1 = start.tolist()
    alpha = []
    scale = []
    for t, (b0, b1) in enumerate(dens.tolist()):
        if t > 0:
            prev0, prev1 = alpha[-1]
            p0 = prev0 * a00 + prev1 * a10
            p1 = prev0 * a01 + prev1 * a11
        joint0 = p0 * b0
        joint1 = p1 * b1
        total = max(joint0 + joint1, TINY)
        alpha.append((joint0 / total, joint1 / total))
        scale.append(total)
    return np.array(alpha), np.array(scale)


def _backward(
    dens: np.ndarray, trans: np.ndarray, alpha: np.ndarray, scale: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Scaled backward probabilities and the summed transition posteriors."""
    (a00, a01), (a10, a11) = trans.tolist()
    b = dens.tolist()
    a = alpha.tolist()
    c = scale.tolist()
    n = len(b)
    beta = [(1.0, 1.0)] * n
    xi00 = xi01 = xi10 = xi11 = 0.0
    for t in range(n - 2, -1, -1):
        w0 = b[t + 1][0] * beta[t + 1][0] / c[t + 1]
        w1 = b[t + 1][1] * beta[t + 1][1] / c[t + 1]
        beta[t] = (a00 * w0 + a01 * w1, a10 * w0 + a11 * w1)
        xi00 += a[t][0] * a00 * w0
        xi01 += a[t][0] * a01 * w1
        xi10 += a[t][1] * a10 * w0
        xi11 += a[t][1] * a11 * w1
    return np.array(beta), np.array([[xi00, xi01], [xi10, xi11]])


def _stress_probability(returns: np.ndarray) -> float:
    """Filtered probability of the high-variance state on the last observation."""
    x = returns * HMM_SCALE
    sample_var = float(np.var(x, ddof=1))
    if not math.isfinite(sample_var) or sample_var <= 0.0:
        return math.nan

    mean = np.full(2, float(x.mean()))
    var = np.array([0.5 * sample_var, 2.0 * sample_var])
    trans = np.array([[0.98, 0.02], [0.02, 0.98]])
    start = np.array([0.5, 0.5])
    floor = HMM_VAR_FLOOR * sample_var

    previous = -math.inf
    for _ in range(HMM_MAX_ITER):
        dens, shift = _densities(x, mean, var)
        alpha, scale = _forward(dens, trans, start)
        log_likelihood = float(np.log(scale).sum() + shift.sum())
        if log_likelihood - previous < HMM_TOL:
            break
        previous = log_likelihood

        beta, xi = _backward(dens, trans, alpha, scale)
        gamma = alpha * beta
        gamma = gamma / np.maximum(gamma.sum(axis=1, keepdims=True), TINY)
        weight = np.maximum(gamma.sum(axis=0), TINY)

        start = gamma[0]
        trans = xi / np.maximum(xi.sum(axis=1, keepdims=True), TINY)
        mean = (gamma * x[:, None]).sum(axis=0) / weight
        var = np.maximum((gamma * (x[:, None] - mean) ** 2).sum(axis=0) / weight, floor)

    dens, _ = _densities(x, mean, var)
    alpha, _ = _forward(dens, trans, start)
    stress = 1 if var[1] >= var[0] else 0
    return float(alpha[-1, stress])


class Strategy(BaseStrategy):
    universe = ["ZN=F", "CL=F"]
    rebalance = "M"
    lookback = HMM_MAX_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        bond = self._bond_weight(prices[BOND])
        crude = self._crude_weight(prices[CRUDE])
        total = bond + crude
        if total > MAX_GROSS:
            bond *= MAX_GROSS / total
            crude *= MAX_GROSS / total
        return {BOND: float(bond), CRUDE: float(crude)}

    def _bond_weight(self, price: pd.Series) -> float:
        returns = _returns(price)
        if len(returns) < HMM_MIN_RETURNS:
            return 0.0
        weight = _base_weight(returns)
        if weight == 0.0:
            return 0.0
        probability = _stress_probability(returns.iloc[-HMM_MAX_RETURNS:].to_numpy(dtype=float))
        if not math.isfinite(probability):
            return 0.0
        if probability > STRESS_THRESHOLD:
            weight *= FILTER_MULTIPLIER
        return weight

    def _crude_weight(self, price: pd.Series) -> float:
        valid = price.dropna()
        if len(valid) < TREND_WINDOW:
            return 0.0
        weight = _base_weight(_returns(valid))
        average = float(valid.iloc[-TREND_WINDOW:].mean())
        if float(valid.iloc[-1]) < average:
            weight *= FILTER_MULTIPLIER
        return weight
