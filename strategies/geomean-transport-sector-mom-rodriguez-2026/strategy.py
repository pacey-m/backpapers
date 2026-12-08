"""Persistent subspace momentum with geometric-mean transport (sector ETFs).

Paper: Rodriguez Dominguez, A. (2026), "A Second Order Transport Scheme for
Dynamic Portfolio Subspaces under a Varying Risk Metric", arXiv:2611.20911.

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY (n = 9). The strategy
   decides at the last session of each month.
2. Risk metric Q: take the simple daily returns of the 9 ETFs over the last 504
   sessions. Compute the sample covariance S (divide by T). Shrink S toward a
   scaled identity m*I (m = trace(S)/n) using the Ledoit-Wolf (2004) optimal
   intensity, clipped to [0, 1]. Add 1e-10*I. The result is Q.
3. Subspace: let E be the k = 4 eigenvectors of Q with the largest eigenvalues.
   Compute Qi = inverse of Q and M = Qi - (Qi 1 1' Qi)/(1' Qi 1). Compute
   U = M E (E' M' Q M E)^(-1/2), using the symmetric inverse square root from an
   eigendecomposition. The columns of U satisfy U' Q U = I and sum to zero.
4. Signal s: for each ETF, the compounded return from the close 273 sessions
   ago to the close 21 sessions ago. Clip each value to the cross-sectional
   median +/- 4 MAD. Then subtract the cross-sectional mean.
5. New local target coefficients: c_new = U' s. If c_new is all zeros, set the
   active part to zero. Otherwise rescale c_new so that
   sqrt(252) * ||c_new|| = 0.05 (5% annualized active volatility).
6. Transport the previous target: G = Q_prev^(1/2) (Q_prev^(-1/2) Q
   Q_prev^(-1/2))^(1/2) Q_prev^(1/2); O = U' G U_prev; R = W V' from the SVD
   O = W Sigma V'; c_trans = R c_prev.
7. Blend: c = 0.75 * c_trans + 0.25 * c_new. Rescale c to 5% annualized active
   volatility as above.
8. First decision, or an overlap whose smallest singular value is below 1e-10
   times its largest: use c = c_new (no transport).
9. Weights: w = (1/9) * 1 + lambda * U c, lambda = 1 unless sum(|w|) > 2; then
   the largest lambda in [0, 1] with sum(|w|) <= 2, found by bisection.
   Weights sum to 1; shorts in individual ETFs are allowed.
10. Store c_prev = lambda * c, U_prev = U, Q_prev = Q for the next decision.
    Hold the weights until the next month-end.

Implementation notes
* The engine forbids state on ``self`` (outputs must depend only on the
  input), so the persistent chain (rule 10) is rebuilt inside each call: the
  update is run at every month-end in the window that has 505 prices (504
  returns) of history, starting from c = c_new at the earliest one, and ending
  at the decision date. With lookback = 700 this chain covers about the last
  nine month-ends; older history of the target is forgotten. This is a
  truncation of the paper's infinitely persistent state.
* Month-ends are the last row of each calendar month in the window; the
  decision date (the last row) is always the final step, including the engine's
  forced first decision, which is not a month-end.
* Ledoit-Wolf on demeaned returns X: S = X'X/T, m = trace(S)/n,
  d2 = ||S - mI||_F^2, b2 = min(d2, sum_t ||x_t x_t' - S||_F^2 / T^2),
  Q = (b2/d2) m I + (1 - b2/d2) S (Q = S if d2 = 0), plus 1e-10 I.
* All symmetric square roots / inverse square roots use eigh with eigenvalues
  clipped at 1e-12. If MAD = 0 the clipping is skipped. Bisection: 50 steps.
* With fewer than 505 prices the strategy holds equal weight (no active part).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_RET = 504          # returns in the covariance window
K = 4                # subspace rank
LONG = 273           # signal start: close 273 sessions ago
SKIP = 21            # signal end: close 21 sessions ago
MAD_MULT = 4.0
TARGET_VOL = 0.05
ANN = 252.0
KEEP = 0.75          # weight on the transported previous target
RIDGE = 1e-10
EIG_FLOOR = 1e-12
SV_TOL = 1e-10
MAX_GROSS = 2.0
BISECT_STEPS = 50


def _sym_pow(a: np.ndarray, p: float) -> np.ndarray:
    a = 0.5 * (a + a.T)
    vals, vecs = np.linalg.eigh(a)
    vals = np.clip(vals, EIG_FLOOR, None) ** p
    return (vecs * vals) @ vecs.T


def _risk_metric(rets: np.ndarray) -> np.ndarray:
    t, n = rets.shape
    x = rets - rets.mean(axis=0)
    s = x.T @ x / t
    m = np.trace(s) / n
    d2 = float(np.sum((s - m * np.eye(n)) ** 2))
    if d2 > 0.0:
        outer = x[:, :, None] * x[:, None, :] - s[None, :, :]
        b2 = min(d2, float(np.sum(outer ** 2)) / t ** 2)
        delta = min(max(b2 / d2, 0.0), 1.0)
        q = delta * m * np.eye(n) + (1.0 - delta) * s
    else:
        q = s
    return q + RIDGE * np.eye(n)


def _frame(q: np.ndarray) -> np.ndarray:
    n = q.shape[0]
    q = 0.5 * (q + q.T)
    vals, vecs = np.linalg.eigh(q)
    e = vecs[:, np.argsort(vals)[::-1][:K]]
    qi = np.linalg.inv(q)
    ones = np.ones(n)
    qi1 = qi @ ones
    mm = qi - np.outer(qi1, qi1) / float(ones @ qi1)
    me = mm @ e
    a = me.T @ q @ me
    return me @ _sym_pow(a, -0.5)


def _signal(p: np.ndarray, i: int) -> np.ndarray:
    s = p[i - SKIP] / p[i - LONG] - 1.0
    med = np.median(s)
    mad = np.median(np.abs(s - med))
    if mad > 0.0:
        s = np.clip(s, med - MAD_MULT * mad, med + MAD_MULT * mad)
    return s - s.mean()


def _to_target(c: np.ndarray) -> np.ndarray:
    norm = float(np.linalg.norm(c))
    if not math.isfinite(norm) or norm == 0.0:
        return np.zeros_like(c)
    return c * (TARGET_VOL / (math.sqrt(ANN) * norm))


def _gross(active: np.ndarray, lam: float, base: float) -> float:
    return float(np.sum(np.abs(base + lam * active)))


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n = len(self.universe)
        base = 1.0 / n
        p = prices[self.universe].to_numpy(dtype=float)
        rows = len(p)
        if rows < N_RET + 1:
            return {t: base for t in self.universe}

        # Positions of month-end rows (last row of each calendar month).
        pos = pd.Series(np.arange(rows), index=prices.index)
        steps = [int(i) for i in pos.groupby(prices.index.to_period("M")).max()]
        steps = sorted(i for i in steps if i >= N_RET)

        rets = p[1:] / p[:-1] - 1.0   # rets[j] is the return ending at row j+1
        c_prev = u_prev = q_prev = None
        w = np.full(n, base)
        for i in steps:
            q = _risk_metric(rets[i - N_RET:i])
            u = _frame(q)
            c_new = _to_target(u.T @ _signal(p, i))
            c = c_new
            if c_prev is not None:
                qp_half = _sym_pow(q_prev, 0.5)
                qp_ihalf = _sym_pow(q_prev, -0.5)
                g = qp_half @ _sym_pow(qp_ihalf @ q @ qp_ihalf, 0.5) @ qp_half
                o = u.T @ g @ u_prev
                wsv, sig, vt = np.linalg.svd(o)
                if sig[0] > 0.0 and sig[-1] >= SV_TOL * sig[0]:
                    c_trans = (wsv @ vt) @ c_prev
                    c = _to_target(KEEP * c_trans + (1.0 - KEEP) * c_new)
            active = u @ c
            lam = 1.0
            if _gross(active, 1.0, base) > MAX_GROSS:
                lo, hi = 0.0, 1.0
                for _ in range(BISECT_STEPS):
                    mid = 0.5 * (lo + hi)
                    if _gross(active, mid, base) <= MAX_GROSS:
                        lo = mid
                    else:
                        hi = mid
                lam = lo
            w = base + lam * active
            c_prev, u_prev, q_prev = lam * c, u, q

        if not np.all(np.isfinite(w)):
            return {t: base for t in self.universe}
        return {t: float(w[j]) for j, t in enumerate(self.universe)}
