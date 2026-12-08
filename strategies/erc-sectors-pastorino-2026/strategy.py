"""Equal risk contribution portfolio of US sector ETFs (240-day window).

Paper: Pastorino, C. and Uberti, P. (2026), "Risk Budget Allocation: Does the
Risk Metric Matter?", arXiv:2612.08778.

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY.
2. On every session, take the last 241 adjusted closes of each ETF (the current
   close included) and compute 240 daily simple returns. Then compute the 9x9
   sample covariance matrix V of these returns.
3. Target risk budgets are equal: b_i = 1/9 for every ETF.
4. Solve for the equal-risk-contribution weights with cyclical coordinate
   descent on y (minimise 0.5*y'Vy - sum_i b_i*ln(y_i), y > 0). Start from
   y_i = 1/sqrt(V_ii).
5. In each sweep, for i = 1..9, set c = (V y)_i - V_ii*y_i, then update
   y_i = (-c + sqrt(c^2 + 4*V_ii*b_i)) / (2*V_ii).
6. Repeat the sweeps until the maximum absolute change in the normalised
   weights is below 1e-10, or for at most 500 sweeps.
7. Final weights are x_i = y_i / sum(y). Each sector's risk contribution
   x_i*(V x)_i / sqrt(x'Vx) is then the same share (1/9) of portfolio volatility.
8. Hold these weights; they are long-only, sum to 1 and use no cash or
   leverage. Rebalance to the new target every session.

Implementation notes
* lookback = 241 sessions gives exactly the 240 daily returns of rule 2.
  V is the sample covariance (ddof=1); the scaling does not change the
  normalised weights.
* Updates within a sweep are cyclical (Gauss-Seidel): (V y)_i uses the y values
  already updated earlier in the same sweep. Convergence is checked once per
  sweep on the normalised weights y / sum(y).
* If fewer than 241 complete closes are available (or any is missing), no
  position is held ({}). If V has a non-positive or non-finite diagonal entry,
  or the solver gives a non-finite result, the previous weights are kept
  (return None).
* Initialisation is deterministic (y_i = 1/sqrt(V_ii)); no randomness.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 240
TOL = 1e-10
MAX_SWEEPS = 500
TICKERS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


def _erc_weights(cov: np.ndarray, budgets: np.ndarray) -> np.ndarray:
    """Cyclical coordinate descent for risk-budgeting weights (rules 4-7)."""
    n = len(budgets)
    diag = np.diag(cov)
    y = 1.0 / np.sqrt(diag)
    x_old = y / y.sum()
    for _ in range(MAX_SWEEPS):
        for i in range(n):
            c = float(cov[i] @ y) - diag[i] * y[i]
            y[i] = (-c + math.sqrt(c * c + 4.0 * diag[i] * budgets[i])) / (2.0 * diag[i])
        x_new = y / y.sum()
        if float(np.max(np.abs(x_new - x_old))) < TOL:
            x_old = x_new
            break
        x_old = x_new
    return x_old


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "D"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        window = prices[TICKERS].iloc[-(WINDOW + 1):]
        if len(window) < WINDOW + 1 or window.isna().to_numpy().any():
            return {}
        rets = window.pct_change().iloc[1:].to_numpy(dtype=float)
        if not np.isfinite(rets).all():
            return {}
        cov = np.cov(rets, rowvar=False, ddof=1)
        diag = np.diag(cov)
        if not np.isfinite(cov).all() or (diag <= 0.0).any():
            return None
        budgets = np.full(len(TICKERS), 1.0 / len(TICKERS))
        x = _erc_weights(cov, budgets)
        if not np.isfinite(x).all():
            return None
        return {t: float(w) for t, w in zip(TICKERS, x)}
