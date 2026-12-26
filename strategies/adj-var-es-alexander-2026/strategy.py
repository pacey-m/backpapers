"""Long-short mean-risk allocation with a combined VaR and Expected Shortfall limit.

Paper: Alexander, J., Laudagé, C. and Sass, J. (2026), "Beyond regulatory VaR:
The impact of internal ES on portfolio selection", arXiv:2612.30892.

Rules (meta.json "rules"):
1. Decide at the last session of each month. Assets in order: BIL (money market),
   IEF (government bonds), SPY (equities), REET (real estate), GBTC (Bitcoin).
2. Take the last 127 sessions on which all five have an adjusted close and compute
   the 126 daily log returns. Let m be their mean times 252 and S their sample
   covariance matrix times 252 (one-year horizon).
3. Model the one-year simple return of asset i as R_i = exp(Z_i) - 1, with Z
   jointly normal with mean m and covariance S. Its expected value is
   mu_i = exp(m_i + S_ii/2) - 1.
4. Scenarios: draw a 5,000 by 5 matrix of standard normals once with
   numpy.random.default_rng(12345), append its negative (10,000 scenarios in
   total), and reuse the same draws at every date. Set Z = m + L e, where L is the
   Cholesky factor of S.
5. Candidate portfolios (weights as fractions of NAV): GBTC in {-0.025, -0.0125,
   0, 0.0125, 0.025}; SPY from -0.20 to 0.20 in steps of 0.05; REET from -0.25 to
   0.25 in steps of 0.05; IEF from -1.00 to 1.00 in steps of 0.10; BIL = 1 minus
   the sum of the other four.
6. Keep only candidates with BIL between -1.00 and 1.00 and with a sum of absolute
   weights of at most 2.
7. For each candidate, the portfolio return in each scenario is X = sum of weight
   times R_i. VaR = minus the 50th smallest X (0.5% level). ES = minus the mean of
   the 500 smallest X (5% level). The risk is max(VaR, ES + 0.05), which is the
   adjusted VaR-ES with an internal limit of c2 = -0.05.
8. Among candidates with expected return (sum of weight times mu_i) of at least
   0.10, choose the one with the lowest risk. Break ties by higher expected
   return, then by lower sum of absolute weights.
9. If no candidate reaches an expected return of 0.10, choose the candidate with
   the highest expected return.
10. Hold the chosen weights until the next month-end. Before 127 common sessions
    are available, hold nothing.

Implementation notes
* DEPARTURE FROM RULE 4: the engine forbids numpy.random, so the 5,000 by 5
  standard normals are not drawn with default_rng(12345). They are deterministic
  quasi-random draws: Halton points (indices 1 to 5,000, prime bases 2 to 13)
  mapped to normals with the Box-Muller transform, keeping the first five of the
  six columns. The antithetic copies and the reuse at every date follow the rule.
* The scenario draws and the candidate grid are built once, at import.
* 1e-12 is added to the diagonal of S for the Cholesky factorisation only.
* Risk values (and expected returns in the tie-break) within 1e-12 are ties.
* The engine's forced initial decision is not a month-end; the same rules are
  applied to the data available on that date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = ["BIL", "IEF", "SPY", "REET", "GBTC"]
SESSIONS = 127
ANNUALISE = 252.0
HALF_SCENARIOS = 5000
VAR_COUNT = 50        # 0.5% of 10,000 scenarios
ES_COUNT = 500        # 5% of 10,000 scenarios
ES_LIMIT_OFFSET = 0.05
TARGET_RETURN = 0.10
MAX_GROSS = 2.0
BIL_BOUND = 1.0
JITTER = 1e-12
TOL = 1e-9
TIE_TOL = 1e-12
CHUNK = 500


def _halton(count: int, base: int) -> np.ndarray:
    index = np.arange(1, count + 1)
    result = np.zeros(count)
    fraction = 1.0
    while index.any():
        fraction /= base
        result += fraction * (index % base)
        index //= base
    return result


def _scenario_draws() -> np.ndarray:
    columns = []
    for radius_base, angle_base in ((2, 3), (5, 7), (11, 13)):
        radius = np.sqrt(-2.0 * np.log(_halton(HALF_SCENARIOS, radius_base)))
        angle = 2.0 * math.pi * _halton(HALF_SCENARIOS, angle_base)
        columns.append(radius * np.cos(angle))
        columns.append(radius * np.sin(angle))
    half = np.column_stack(columns[: len(ASSETS)])
    return np.vstack([half, -half])


def _candidate_grid() -> np.ndarray:
    """Admissible weight vectors, one per row, columns in ASSETS order."""
    ief, spy, reet, gbtc = np.meshgrid(
        np.arange(-10, 11) / 10,
        np.arange(-4, 5) / 20,
        np.arange(-5, 6) / 20,
        np.arange(-2, 3) / 80,
        indexing="ij",
    )
    others = np.column_stack([ief.ravel(), spy.ravel(), reet.ravel(), gbtc.ravel()])
    bil = 1.0 - others.sum(axis=1)
    grid = np.column_stack([bil, others])
    keep = (np.abs(bil) <= BIL_BOUND + TOL) & (np.abs(grid).sum(axis=1) <= MAX_GROSS + TOL)
    return grid[keep]


DRAWS = _scenario_draws()
GRID = _candidate_grid()


def _risk(returns: np.ndarray, candidates: np.ndarray) -> np.ndarray:
    """max(VaR, ES + 0.05) of each candidate over the scenario returns."""
    risk = np.empty(len(candidates))
    for start in range(0, len(candidates), CHUNK):
        outcomes = returns @ candidates[start : start + CHUNK].T
        tail = np.partition(outcomes, (VAR_COUNT - 1, ES_COUNT - 1), axis=0)
        value_at_risk = -tail[VAR_COUNT - 1]
        shortfall = -tail[:ES_COUNT].mean(axis=0)
        risk[start : start + CHUNK] = np.maximum(value_at_risk, shortfall + ES_LIMIT_OFFSET)
    return risk


class Strategy(BaseStrategy):
    universe = ["BIL", "IEF", "SPY", "REET", "GBTC"]
    rebalance = "M"
    lookback = 150  # 127 common sessions plus room for any dropped rows

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        common = prices[ASSETS].dropna()
        if len(common) < SESSIONS:
            return {}

        log_returns = np.diff(np.log(common.iloc[-SESSIONS:].to_numpy(dtype=float)), axis=0)
        mean = log_returns.mean(axis=0) * ANNUALISE
        cov = np.cov(log_returns, rowvar=False) * ANNUALISE

        expected = GRID @ (np.exp(mean + np.diag(cov) / 2.0) - 1.0)
        feasible = np.flatnonzero(expected >= TARGET_RETURN - TOL)

        if len(feasible) == 0:
            best = int(np.argmax(expected))
        else:
            chol = np.linalg.cholesky(cov + JITTER * np.eye(len(ASSETS)))
            scenario_returns = np.expm1(mean + DRAWS @ chol.T)
            risk = _risk(scenario_returns, GRID[feasible])
            tied = feasible[risk <= risk.min() + TIE_TOL]
            tied = tied[expected[tied] >= expected[tied].max() - TIE_TOL]
            gross = np.abs(GRID[tied]).sum(axis=1)
            best = int(tied[np.argmin(gross)])

        return {ticker: float(weight) for ticker, weight in zip(ASSETS, GRID[best])}
