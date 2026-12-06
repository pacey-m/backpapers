"""Information-ratio-maximising sector tilts against an equal-weight benchmark.

Paper: Rosaler, J., Kimura, K., Chen, H., Feng, G. and Mbanga, D. (2026),
"Reinforcement Learning of Active Weights for Portfolio Optimization",
arXiv:2612.04137. This is the classical mean-variance comparison from the paper.

Rules (meta.json "rules"):
1. Universe: the 10 sector ETFs XLB, XLE, XLF, XLI, XLK, XLP, XLRE, XLU, XLV,
   XLY (N = 10). Benchmark weights are fixed at w_b = 1/N each.
2. On the last session of each month, compute daily simple returns from
   adjusted closes over all available history in the window, up to the most
   recent 700 returns. Require at least 252 returns; before that, hold the
   benchmark (10% in each ETF).
3. Exponential weights: the return k sessions before the decision date (k = 0
   for the latest) gets raw weight exp(-k/360). Normalise the weights to sum to 1.
4. Expected returns mu: the exponentially weighted mean of each ETF's daily returns.
5. Covariance: S = sum_t w_t x_t x_t', where x_t is the vector of returns
   demeaned by mu.
6. Ledoit-Wolf shrinkage toward a scaled identity: m = trace(S)/N,
   d2 = ||S - m I||_F^2 / N, b2bar = sum_t w_t^2 ||x_t x_t' - S||_F^2 / N,
   b2 = min(b2bar, d2), delta = b2/d2 (0 if d2 = 0),
   Sigma = delta m I + (1 - delta) S.
7. Active weights w_a (sum zero) maximise
   R(w_a) = (mu . w_a - 0.0002 * sum|w_a - w_a_prev|) / sqrt(w_a' Sigma w_a),
   where w_a_prev is the previous month's target active weight vector (all
   zeros at the first decision).
8. Constraints: (i) sum of w_a = 0; (ii) w_b + w_a >= 0 for every ETF;
   (iii) turnover cap sum|w_a - w_a_prev| <= 0.05.
9. Solver: greedy search from w_a = w_a_prev. Current ratio is R(w_a_prev), or
   0 if w_a_prev is all zeros. Each step tries every ordered pair (i, j), i != j,
   moving 0.0025 from ETF i to ETF j; keeps only moves that respect all
   constraints and do not produce w_a = 0; picks the highest R; applies it only
   if it raises R by more than 1e-10, else stops. At most 20 steps, and stop
   once no feasible move remains.
10. Portfolio target: w = w_b + w_a (long-only, sums to 1). The target active
    weights become w_a_prev for the next month.

Implementation notes
* The engine forbids state between calls, so w_a_prev is reconstructed from
  ctx.holdings: the previous target was set at the close of the session after
  the previous month-end and has since drifted with prices. Dividing each
  holding by its price growth since that execution close and renormalising to
  sum 1 undoes the drift exactly; the result minus 1/N is then snapped to the
  0.0025 grid on which every target lies (all targets start from zero and move
  in 0.0025 steps). If snapping breaks sum-zero or no-shorting, the unsnapped
  value is used. With no holdings, w_a_prev = 0. (At the engine's forced first
  decision and the month-end right after it, the execution date may be off by a
  few sessions; the grid snapping absorbs the small error.)
* lookback = 701 rows gives up to 700 returns. XLRE launched in October 2015,
  so the engine starts the backtest once 701 sessions are available (late
  start, mid-2018). The engine never passes partial history, so the 252-return
  check is kept only for completeness.
* Ties between moves are broken by the first (i, j) in universe order; the
  no-shorting and turnover bounds use a 1e-12 tolerance. Float64 throughout.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY"]
N = len(TICKERS)
W_B = 1.0 / N
MAX_RETURNS = 700
MIN_RETURNS = 252
TAU = 360.0
COST = 0.0002
TURNOVER_CAP = 0.05
STEP = 0.0025
MAX_STEPS = 20
IMPROVE_TOL = 1e-10
TOL = 1e-12


def _ratio(wa: np.ndarray, prev: np.ndarray, mu: np.ndarray, sigma: np.ndarray) -> float:
    var = float(wa @ sigma @ wa)
    if var <= 0.0:
        return -np.inf
    num = float(mu @ wa) - COST * float(np.abs(wa - prev).sum())
    return num / float(np.sqrt(var))


def _feasible(wa: np.ndarray, prev: np.ndarray) -> bool:
    if abs(float(wa.sum())) > 1e-9:
        return False
    if np.any(W_B + wa < -TOL):
        return False
    if float(np.abs(wa - prev).sum()) > TURNOVER_CAP + TOL:
        return False
    return True


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "M"
    lookback = MAX_RETURNS + 1

    def _previous_active(self, prices: pd.DataFrame, ctx: Context) -> np.ndarray:
        held = np.array([float(ctx.holdings.get(t, 0.0)) for t in TICKERS], dtype=np.float64)
        if held.sum() <= 0.0:
            return np.zeros(N)
        periods = prices.index.to_period("M")
        before = np.flatnonzero(periods < periods[-1])
        exec_pos = int(before[-1]) + 1 if len(before) else 0
        exec_pos = min(exec_pos, len(prices) - 1)
        growth = (prices.iloc[-1] / prices.iloc[exec_pos])[TICKERS].to_numpy(dtype=np.float64)
        raw = held / growth
        target = raw / raw.sum()
        wa = target - W_B
        snapped = np.round(wa / STEP) * STEP
        if abs(float(snapped.sum())) <= 1e-9 and np.all(W_B + snapped >= -TOL):
            return snapped
        return wa

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = prices[TICKERS].pct_change().iloc[1:].dropna(how="any").iloc[-MAX_RETURNS:]
        if len(rets) < MIN_RETURNS:
            return {t: W_B for t in TICKERS}

        r = rets.to_numpy(dtype=np.float64)
        T = r.shape[0]
        k = np.arange(T - 1, -1, -1, dtype=np.float64)
        w = np.exp(-k / TAU)
        w = w / w.sum()

        mu = w @ r
        x = r - mu
        s = (x * w[:, None]).T @ x
        m = float(np.trace(s)) / N
        d2 = float(((s - m * np.eye(N)) ** 2).sum()) / N
        xx = (x * x).sum(axis=1)
        xsx = np.einsum("ti,ij,tj->t", x, s, x)
        dev = xx ** 2 - 2.0 * xsx + float((s ** 2).sum())
        b2bar = float((w ** 2 * dev).sum()) / N
        delta = min(b2bar, d2) / d2 if d2 > 0.0 else 0.0
        sigma = delta * m * np.eye(N) + (1.0 - delta) * s

        prev = self._previous_active(prices, ctx)
        wa = prev.copy()
        current = 0.0 if not np.any(prev != 0.0) else _ratio(wa, prev, mu, sigma)

        for _ in range(MAX_STEPS):
            best_r = -np.inf
            best_wa = None
            for i in range(N):
                for j in range(N):
                    if i == j:
                        continue
                    cand = wa.copy()
                    cand[i] -= STEP
                    cand[j] += STEP
                    if not np.any(np.abs(cand) > TOL):
                        continue
                    if not _feasible(cand, prev):
                        continue
                    rr = _ratio(cand, prev, mu, sigma)
                    if rr > best_r:
                        best_r = rr
                        best_wa = cand
            if best_wa is None or not (best_r > current + IMPROVE_TOL):
                break
            wa = best_wa
            current = best_r

        target = W_B + wa
        return {t: float(max(target[n], 0.0)) for n, t in enumerate(TICKERS)}
