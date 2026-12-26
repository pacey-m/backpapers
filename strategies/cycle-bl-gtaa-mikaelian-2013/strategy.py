"""Business-cycle Black-Litterman global tactical asset allocation.

Paper: Mikaelian, A. (2013), "Cycle-Adjusted Capital market expectations under
Black-Litterman framework in Global tactical asset allocation", Review of
Business and Economics Studies.

Rules (meta.json "rules"):
1. Rebalance at the last session of each month. Traded assets are SPY, EFA, IEF,
   LQD, VNQ and DBC; ^TNX and ^IRX are signals only and always have weight 0.
   Month-end values are the last available close of each calendar month up to
   and including the decision date.
2. Signals: 'up' is true if SPY's month-end close is above the simple average of
   its last 10 month-end closes (including the current one). S = ^TNX minus ^IRX
   at the current month-end, in percentage points. dr = ^IRX at the current
   month-end minus ^IRX six month-ends earlier.
3. Classify the phase. If not up and dr <= 0: Recession. If not up and dr > 0:
   Slowdown. If up and S < 0.5: Late upswing. If up, S >= 1.5 and dr <= 0.25:
   Initial recovery. Otherwise (up): Early upswing.
4. View scores in the order (SPY, EFA, IEF, LQD, VNQ, DBC):
   Initial recovery (+1, +1, 0, +1, +1, 0); Early upswing (+1, +1, -1, 0, +1, +1);
   Late upswing (0, 0, -1, -1, 0, +1); Slowdown (-1, -1, +1, 0, -1, 0);
   Recession (-1, -1, +1, 0, -1, -1).
5. Covariance: Sigma is the sample covariance of daily simple returns of the six
   traded assets over the last 504 sessions, multiplied by 252.
6. Equilibrium portfolio w_eq in the same order: (0.35, 0.20, 0.20, 0.10, 0.05,
   0.10). Implied returns Pi = delta * Sigma * w_eq with delta = 2.5.
7. Views: one absolute view on every asset (P = identity),
   Q_i = Pi_i + 0.3 * score_i * sigma_i, where sigma_i = sqrt(Sigma_ii). A score
   of 0 is a view equal to the implied return. tau = 0.05 and Omega is the
   diagonal of tau * Sigma.
8. Posterior returns:
   mu = Pi + tau*Sigma * inverse(tau*Sigma + Omega) * (Q - Pi).
9. Weights: maximise mu'w - (delta/2) * w'Sigma w subject to every weight >= 0
   and the weights summing to 1 (long only, fully invested, no leverage). Hold
   these weights until the next month-end.
10. If fewer than 504 daily returns for the traded assets or fewer than 10
    month-ends of signal data are available, hold no position.

Implementation notes
* Missing signal days are forward-filled before month-end values are taken.
* Returns are computed only on rows where all six ETFs have prices.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end value.
* The long-only, fully invested optimum is found exactly and deterministically:
  for every subset of assets, solve the first-order conditions with the other
  weights at zero, and keep the feasible solution with the highest objective.
* Weights below 1e-6 are set to zero and the rest renormalised.
* lookback = 520 sessions covers the 505 prices needed for 504 returns.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = ["SPY", "EFA", "IEF", "LQD", "VNQ", "DBC"]
LONG_YIELD = "^TNX"
SHORT_RATE = "^IRX"

TREND_MONTHS = 10
RATE_CHANGE_MONTHS = 6
LATE_SPREAD = 0.5
RECOVERY_SPREAD = 1.5
RECOVERY_MAX_RATE_CHANGE = 0.25

COV_SESSIONS = 504
ANNUALISATION = 252.0
W_EQ = [0.35, 0.20, 0.20, 0.10, 0.05, 0.10]
DELTA = 2.5
TAU = 0.05
VIEW_SIZE = 0.3
MIN_WEIGHT = 1e-6

# Scores in the order of TRADED.
SCORES = {
    "initial_recovery": (1, 1, 0, 1, 1, 0),
    "early_upswing": (1, 1, -1, 0, 1, 1),
    "late_upswing": (0, 0, -1, -1, 0, 1),
    "slowdown": (-1, -1, 1, 0, -1, 0),
    "recession": (-1, -1, 1, 0, -1, -1),
}


def _phase(up: bool, spread: float, rate_change: float) -> str:
    if not up:
        return "recession" if rate_change <= 0.0 else "slowdown"
    if spread < LATE_SPREAD:
        return "late_upswing"
    if spread >= RECOVERY_SPREAD and rate_change <= RECOVERY_MAX_RATE_CHANGE:
        return "initial_recovery"
    return "early_upswing"


def _optimise(mu: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    """Maximise mu'w - DELTA/2 w'Sigma w with w >= 0 and sum(w) = 1."""
    n = len(mu)
    best_w = np.zeros(n)
    best_value = -math.inf
    for mask in range(1, 2 ** n):
        active = [i for i in range(n) if (mask >> i) & 1]
        k = len(active)
        kkt = np.zeros((k + 1, k + 1))
        kkt[:k, :k] = DELTA * sigma[np.ix_(active, active)]
        kkt[:k, k] = 1.0
        kkt[k, :k] = 1.0
        solution = np.linalg.solve(kkt, np.append(mu[active], 1.0))[:k]
        if (solution < -1e-12).any():
            continue
        w = np.zeros(n)
        w[active] = np.clip(solution, 0.0, None)
        value = float(mu @ w - 0.5 * DELTA * (w @ sigma @ w))
        if value > best_value:
            best_w, best_value = w, value
    return best_w


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "IEF", "LQD", "VNQ", "DBC", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices[TRADED].dropna().pct_change().iloc[1:]
        signals = prices[["SPY", LONG_YIELD, SHORT_RATE]].ffill()
        month_end = signals.groupby(signals.index.to_period("M")).last().dropna()
        if len(returns) < COV_SESSIONS or len(month_end) < TREND_MONTHS:
            return {}

        spy = month_end["SPY"]
        up = bool(spy.iloc[-1] > spy.iloc[-TREND_MONTHS:].mean())
        short_rate = month_end[SHORT_RATE]
        spread = float(month_end[LONG_YIELD].iloc[-1] - short_rate.iloc[-1])
        rate_change = float(short_rate.iloc[-1] - short_rate.iloc[-1 - RATE_CHANGE_MONTHS])
        scores = np.array(SCORES[_phase(up, spread, rate_change)], dtype=float)

        sigma = returns.iloc[-COV_SESSIONS:].cov().to_numpy() * ANNUALISATION
        implied = DELTA * sigma @ np.array(W_EQ)
        views = implied + VIEW_SIZE * scores * np.sqrt(np.diag(sigma))
        tau_sigma = TAU * sigma
        omega = np.diag(np.diag(tau_sigma))
        mu = implied + tau_sigma @ np.linalg.solve(tau_sigma + omega, views - implied)

        w = _optimise(mu, sigma)
        w = np.where(w < MIN_WEIGHT, 0.0, w)
        w = w / w.sum()
        return {ticker: float(weight) for ticker, weight in zip(TRADED, w)}
