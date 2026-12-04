"""Bitcoin short-term momentum with information-ratio threshold selection.

Paper: Wołyniak, J. and Ślepaczuk, R. (2026), "From Forecast Error to Trading
Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly
Bitcoin", arXiv:2612.03609.

Rules (meta.json "rules"):
1. Universe: BTC-USD only. Use adjusted closes on the engine's NYSE session
   calendar. A session-to-session return therefore spans weekends and
   holidays: r_t = P_t / P_{t-1} - 1.
2. Signal on decision date t: the edge e_t equals the latest session return r_t.
3. Threshold grid (in percent): 0.125, 0.25, 0.5, 0.75, 1, 1.5, 2, 2.5, 3, 4,
   5, 7, 10, 12.5, 15, 17.5, 20, 22.5, 25, 27.5, 30. For each threshold tau,
   the candidate position is p_s(tau) = +1 if e_s > tau, -1 if e_s < -tau, and
   0 otherwise.
4. Candidate account for each tau, with timing that mirrors the engine: a
   position decided at the close of session s is filled at the close of s+1
   and earns r_{s+2}. The candidate net return realised at session s+2 is
   (1 - 0.0005 * |p_s(tau) - p_{s-1}(tau)|) * (1 + p_s(tau) * r_{s+2}) - 1.
   Before the first decision the position is 0.
5. Score on date t: use the last W = 252 candidate net returns that are fully
   realised by t (end session at or before t). If fewer than 252 exist, use all
   that exist. With n returns, ARC = exp((252/n) * sum(log(1+R))) - 1,
   ASD = sqrt(252) * sample std of R (ddof = 1), and IR* = ARC / ASD.
6. Selection: a threshold is eligible only if n >= 24, ASD > 0, IR* is finite
   and ARC > 0. Pick the eligible threshold with the highest IR*; if two tie,
   pick the larger threshold. Cash has a score of 0 and wins if no threshold is
   eligible or no IR* is above 0.
7. Target weight on BTC-USD = p_t(tau*), which is +1, -1 or 0, using the
   selected threshold tau* and today's edge e_t. If cash is selected, the
   weight is 0. Uninvested capital stays in cash, which earns nothing.
8. Recompute the selection and target every session (rebalance D).

Implementation notes
* All 21 candidate accounts are rebuilt from the price window on every call.
  The first row of the window has no return, so its candidate position is 0;
  the position before the first row is also 0.
* With lookback = 300 rows there are 298 realised candidate returns, so the
  last 252 never touch the window's start (results do not depend on the
  window length). On early dates with fewer rows, all available returns are
  used, and fewer than 24 means cash.
* A candidate whose returns contain a non-finite value or a factor 1 + R <= 0
  is treated as ineligible. A NaN edge gives position 0.
* IR* ties are compared with a 1e-12 tolerance; the larger threshold wins.
* The full target weight is returned every session; the engine trades only the
  difference from the current holding.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
GRID_PCT = [0.125, 0.25, 0.5, 0.75, 1, 1.5, 2, 2.5, 3, 4, 5, 7, 10, 12.5,
            15, 17.5, 20, 22.5, 25, 27.5, 30]
COST = 0.0005
WINDOW = 252
MIN_N = 24
ANN = 252.0
TIE_TOL = 1e-12


def _positions(edge: np.ndarray, tau: float) -> np.ndarray:
    # NaN comparisons are False, so a missing edge gives position 0.
    return np.where(edge > tau, 1.0, np.where(edge < -tau, -1.0, 0.0))


def _score(rets: np.ndarray) -> float | None:
    """IR* of a candidate's net returns, or None if ineligible."""
    n = len(rets)
    if n < MIN_N or not np.all(np.isfinite(rets)) or np.any(rets <= -1.0):
        return None
    arc = math.exp((ANN / n) * float(np.sum(np.log1p(rets)))) - 1.0
    asd = math.sqrt(ANN) * float(np.std(rets, ddof=1))
    if not asd > 0.0:
        return None
    ir = arc / asd
    if not math.isfinite(ir) or not arc > 0.0:
        return None
    return ir


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices[TICKER].to_numpy(dtype=float)
        if len(px) < 2:
            return {TICKER: 0.0}
        r = np.empty(len(px))
        r[0] = np.nan
        r[1:] = px[1:] / px[:-1] - 1.0
        edge = r  # e_s = r_s

        best_tau: float | None = None
        best_ir = 0.0  # cash scores 0
        for pct in GRID_PCT:  # ascending, so later ties go to the larger tau
            tau = pct / 100.0
            p = _positions(edge, tau)
            prev = np.concatenate(([0.0], p[:-1]))
            cost = COST * np.abs(p - prev)
            if len(p) < 3:
                continue
            # Return realised at index s+2 from the position decided at s.
            rets = (1.0 - cost[:-2]) * (1.0 + p[:-2] * r[2:]) - 1.0
            ir = _score(rets[-WINDOW:])
            if ir is None or not ir > 0.0:
                continue
            if best_tau is None or ir >= best_ir - TIE_TOL:
                best_tau = tau
                best_ir = max(best_ir, ir)

        if best_tau is None:
            return {TICKER: 0.0}
        e_t = edge[-1]
        if not math.isfinite(e_t):
            return {TICKER: 0.0}
        if e_t > best_tau:
            return {TICKER: 1.0}
        if e_t < -best_tau:
            return {TICKER: -1.0}
        return {TICKER: 0.0}
