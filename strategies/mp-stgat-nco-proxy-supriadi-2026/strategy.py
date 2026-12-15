"""VIX-gated downside-risk allocator (multi-period ST-GAT-NCO proxy).

Paper: Supriadi (2026), "Multi-Period Portfolio Optimization via Spatio-Temporal
Graph Attention Networks for Tactical Wealth Accumulation", arXiv:2612.19974.

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, EEM, IEF, TLT, HYG, LQD, GLD, DBC, VNQ, UUP, SHV. ^VIX is
   a signal only and always has weight 0.
2. Decide at each month-end close using month-end closes of the previous 24
   months (including the current one). This gives 24 monthly simple returns
   per ETF.
3. Expected monthly return mu_i = 0.5 * (mean of the last 24 monthly returns)
   + 0.5 * (mean of the last 12 monthly returns).
4. Downside semi-covariance S over the last 24 monthly returns: define
   d_i,t = min(r_i,t, 0); S = (1/24) * sum over t of d_t d_t' (a 12x12
   matrix); then add 1e-6 on the diagonal.
5. VIX state: take month-end ^VIX closes. z = (VIX_now - mean of the last 12
   month-ends including now) / their sample standard deviation. Crisis if
   z >= 1.5 or VIX_now >= 28. Caution if not crisis and z >= 0.75. Otherwise
   normal.
6. Controls: m = 0.25 in crisis, 0.65 in caution, 1.0 in normal.
   gamma = 0.75 * m. lambda = 1.0 + 0.85 if crisis, or 1.0 + 0.35 if caution,
   or 1.0 in normal.
7. Weights w solve: minimise (lambda/2) * w'Sw - 0.55 * gamma * w'mu
   + 0.005 * ||w - w_prev_drifted||^2, where w_prev_drifted is the previous
   target weights drifted by realised returns since the last decision (zero
   vector at the first decision).
8. Constraints: w_i >= 0, w_i <= 0.25 for every ETF, sum of w = 1, and
   w_SHV >= 0.15 in crisis (otherwise w_SHV >= 0).
9. Solve with 500 fixed iterations of projected gradient descent starting
   from equal weights. Use step size 1 / (lambda * largest eigenvalue of S
   + 0.01). Project each step onto the capped simplex with the SHV lower bound
   by bisection on a shift, with clipping to the box bounds.
10. Hold the resulting target weights until the next month-end. Weights sum to
    1, so there is no cash. Orders execute at the next session's close under
    the engine's cost model.

Implementation notes
* Month-end closes are the last close of each calendar month in the window;
  the decision date's close is the latest row (at the engine's forced first
  decision, which is not a month-end, the latest close stands in for it).
  25 month-end closes give the 24 monthly returns.
* w_prev_drifted is read from ctx.holdings: the engine reports the positions
  held at the decision close, i.e. the previous targets drifted by realised
  returns. They are renormalised to sum to 1 (extraction notes); with no
  holdings the vector is zero. This keeps the strategy stateless.
* The projection bisects 100 times on the shift tau so that
  sum(clip(v - tau, lower, upper)) = 1.
* If the window lacks 25 ETF month-ends or 12 VIX month-ends, or any needed
  value is missing, the decision is skipped (return None).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["SPY", "QQQ", "EEM", "IEF", "TLT", "HYG", "LQD", "GLD", "DBC", "VNQ", "UUP", "SHV"]
VIX = "^VIX"
LONG_MONTHS = 24
SHORT_MONTHS = 12
VIX_MONTHS = 12
DIAG_EPS = 1e-6
Z_CRISIS = 1.5
VIX_CRISIS_LEVEL = 28.0
Z_CAUTION = 0.75
RETURN_COEF = 0.55
TURNOVER_COEF = 0.005
CAP = 0.25
SHV_FLOOR_CRISIS = 0.15
PGD_ITERS = 500
BISECT_ITERS = 100


def _project(v: np.ndarray, lower: np.ndarray, upper: np.ndarray) -> np.ndarray:
    """Project v onto {lower <= w <= upper, sum w = 1} by bisection on a shift."""
    lo_tau = float(np.min(v - upper))  # sum = sum(upper) >= 1
    hi_tau = float(np.max(v - lower))  # sum = sum(lower) <= 1
    for _ in range(BISECT_ITERS):
        tau = 0.5 * (lo_tau + hi_tau)
        if np.clip(v - tau, lower, upper).sum() > 1.0:
            lo_tau = tau
        else:
            hi_tau = tau
    return np.clip(v - 0.5 * (lo_tau + hi_tau), lower, upper)


class Strategy(BaseStrategy):
    universe = ETFS + [VIX]
    rebalance = "M"
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        etf_me = month_end[ETFS].iloc[-(LONG_MONTHS + 1):]
        vix_me = month_end[VIX].iloc[-VIX_MONTHS:]
        if len(etf_me) < LONG_MONTHS + 1 or len(vix_me) < VIX_MONTHS:
            return None
        if etf_me.isna().to_numpy().any() or vix_me.isna().to_numpy().any():
            return None

        rets = (etf_me / etf_me.shift(1)).iloc[1:].to_numpy() - 1.0  # 24 x 12
        mu = 0.5 * rets.mean(axis=0) + 0.5 * rets[-SHORT_MONTHS:].mean(axis=0)
        d = np.minimum(rets, 0.0)
        S = d.T @ d / LONG_MONTHS + DIAG_EPS * np.eye(len(ETFS))

        vix_now = float(vix_me.iloc[-1])
        sd = float(vix_me.std(ddof=1))
        z = (vix_now - float(vix_me.mean())) / sd if sd > 0 else 0.0
        crisis = z >= Z_CRISIS or vix_now >= VIX_CRISIS_LEVEL
        caution = (not crisis) and z >= Z_CAUTION
        if crisis:
            m, lam = 0.25, 1.0 + 0.85
        elif caution:
            m, lam = 0.65, 1.0 + 0.35
        else:
            m, lam = 1.0, 1.0
        gamma = 0.75 * m

        prev = np.array([float(ctx.holdings.get(t, 0.0)) for t in ETFS])
        total = prev.sum()
        prev = prev / total if total > 0 else np.zeros(len(ETFS))

        lower = np.zeros(len(ETFS))
        if crisis:
            lower[ETFS.index("SHV")] = SHV_FLOOR_CRISIS
        upper = np.full(len(ETFS), CAP)

        step = 1.0 / (lam * float(np.linalg.eigvalsh(S).max()) + 0.01)
        w = np.full(len(ETFS), 1.0 / len(ETFS))
        for _ in range(PGD_ITERS):
            grad = lam * (S @ w) - RETURN_COEF * gamma * mu + 2.0 * TURNOVER_COEF * (w - prev)
            w = _project(w - step * grad, lower, upper)

        out = {t: float(w[i]) for i, t in enumerate(ETFS)}
        out[VIX] = 0.0
        return out
