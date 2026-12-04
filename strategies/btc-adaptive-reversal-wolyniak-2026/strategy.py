"""Bitcoin reversal with information-ratio threshold selection.

Paper: Wolyniak, J. and Slepaczuk, R. (2026), "From Forecast Error to Trading
Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly
Bitcoin", arXiv:2612.03609.

Rules (meta.json "rules"):
1. Use daily BTC-USD closes taken on NYSE sessions only. Let
   r_t = Close_t / Close_{t-1} - 1 be the return between consecutive NYSE
   sessions; returns over weekends and holidays are folded into the next session.
2. Threshold grid, in percent: 0.125, 0.25, 0.5, 0.75, 1, 1.5, 2, 2.5, 3, 4, 5,
   7, 10, 12.5, 15, 17.5, 20, 22.5, 25, 27.5, 30 (21 bands).
3. Raw reversal signal for band tau on session s: p_s(tau) = -1 if r_s > tau,
   +1 if r_s < -tau, 0 if |r_s| <= tau.
4. Candidate account for each band: the position decided on session s is held
   from the close of session s+1 to the close of session s+2.
5. The candidate's net return realized on session k is
   p_{k-2}(tau) * r_k - 0.001 * |p_{k-2}(tau) - p_{k-3}(tau)|.
6. At each decision session t, build each band's candidate return series from
   the most recent 252 completed rows (realized returns on sessions up to and
   including t). Flat rows count as rows.
7. Score each band with IR* = ARC / ASD, where
   ARC = exp((252 / n) * sum(log(1 + R))) - 1 and
   ASD = sqrt(252) * sample standard deviation of R (ddof = 1).
8. Cash has a score of 0. A band can replace cash only if its IR* is finite and
   strictly positive and its ARC is positive.
9. Choose the band with the highest score. On a tie between positive scores,
   take the larger band; on a zero tie, keep cash.
10. Choose cash if fewer than 24 completed rows are available, the candidate's
    standard deviation is zero or undefined, or no band qualifies.
11. Target weight on BTC-USD at session t: 0 if cash was chosen; otherwise
    -1 if r_t > tau*, +1 if r_t < -tau*, else 0.
12. The rest of the capital stays in uninvested cash. Gross exposure <= 1.

Implementation notes
* Missing closes are forward-filled before computing returns; leading NaNs
  are dropped.
* p for the first row (no return) is 0, which serves as the "initial previous
  position = 0" for the first candidate row's cost. Candidate rows start at
  the third return-bearing session (k >= 3 in row index), so every row uses a
  real p_{k-2}. lookback = 300 leaves enough rows that the trailing 252-row
  window never relies on that initial zero once history is long enough.
* A band whose window contains a return with 1 + R <= 0, a zero/undefined
  standard deviation, or a non-finite ARC/IR* is treated as not qualifying.
* Ties among the top positive scores use a 1e-12 tolerance; the largest tau wins.
* The target weight is returned every session (the candidate accounts assume a
  constant unit exposure each session, so the live position is re-set to the
  target daily, as the extraction notes specify).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
GRID_PCT = [0.125, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 7.0,
            10.0, 12.5, 15.0, 17.5, 20.0, 22.5, 25.0, 27.5, 30.0]
TAUS = np.array(GRID_PCT) / 100.0
WINDOW = 252
MIN_ROWS = 24
COST = 0.001
ANN = 252.0
TIE_TOL = 1e-12


def _signal(r: np.ndarray, tau: np.ndarray) -> np.ndarray:
    """Reversal positions; NaN returns give 0."""
    rr = r[:, None]
    return np.where(rr > tau, -1.0, np.where(rr < -tau, 1.0, 0.0))


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 300

    def _choose_tau(self, r: np.ndarray) -> float | None:
        n_obs = len(r)
        if n_obs < 4:
            return None
        p = _signal(r, TAUS)  # p[0] = 0 because r[0] is NaN
        # Candidate return realized on row k (k = 3..N-1).
        cand = p[1:n_obs - 2] * r[3:, None] - COST * np.abs(p[1:n_obs - 2] - p[0:n_obs - 3])
        cand = cand[-WINDOW:]
        n = cand.shape[0]
        if n < MIN_ROWS:
            return None

        best_score = 0.0
        best_tau = None
        for j, tau in enumerate(TAUS):
            rets = cand[:, j]
            if not np.all(np.isfinite(rets)) or np.any(1.0 + rets <= 0.0):
                continue
            sd = float(np.std(rets, ddof=1))
            if not math.isfinite(sd) or sd <= 0.0:
                continue
            growth = (ANN / n) * float(np.sum(np.log1p(rets)))
            if growth > 700.0:
                continue  # ARC would overflow to inf: not finite
            arc = math.exp(growth) - 1.0
            ir = arc / (math.sqrt(ANN) * sd)
            if not (math.isfinite(ir) and ir > 0.0 and arc > 0.0):
                continue
            # Grid is ascending, so ">= best - tol" keeps the larger tau on ties.
            if best_tau is None or ir > best_score + TIE_TOL:
                best_score, best_tau = ir, float(tau)
            elif abs(ir - best_score) <= TIE_TOL:
                best_tau = float(tau)
        return best_tau

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].ffill().dropna()
        if len(close) < 2:
            return {TICKER: 0.0}
        values = close.to_numpy(dtype=float)
        r = np.full(len(values), np.nan)
        r[1:] = values[1:] / values[:-1] - 1.0

        tau = self._choose_tau(r)
        r_t = float(r[-1])
        if tau is None or not math.isfinite(r_t):
            return {TICKER: 0.0}
        if r_t > tau:
            return {TICKER: -1.0}
        if r_t < -tau:
            return {TICKER: 1.0}
        return {TICKER: 0.0}
