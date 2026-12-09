"""Self-momentum-adjusted rolling mean-variance on sector ETFs.

Paper: Han, C. (2026), "Self-Momentum: Portfolio Choice under Rolling
Estimation", SSRN working paper 7736040. doi:10.2139/ssrn.7736040

Rules (meta.json "rules"):
1. Rebalance on the last session of each month. Use daily simple returns of the
   nine ETFs computed from adjusted closes.
2. Plug-in weights at a month-end t: take the last 252 daily returns up to and
   including t. Set mu = mean daily return x 252 (vector) and
   S = sample covariance x 252.
3. Shrink the covariance: S_shrunk = 0.5 * S + 0.5 * diag(S).
4. Compute raw weights w_raw(t) = inverse(S_shrunk) * mu / 5, where 5 is the
   risk aversion. Weights may be negative.
5. If the sum of absolute values of w_raw(t) exceeds 1.5, scale w_raw(t)
   proportionally so that it equals 1.5.
6. Self-momentum estimate, step 1: for each of the previous 18 month-ends m
   (m before t, each with at least 252 return observations up to m), compute
   w_raw(m) the same way, using only data up to m.
7. Step 2: form the pseudo-return of each such month as the sum of w_raw(m) x
   each ETF's simple return from the close of month-end m to the close of the
   next month-end. This gives 18 monthly pseudo-returns ending at t.
8. Step 3: let v0 be the sample variance of the 18 pseudo-returns and g1, g2, g3
   their autocovariances at lags 1 to 3.
9. Step 4: the long-run variance is LRV = v0 + 2 * (0.75 * g1 + 0.5 * g2 +
   0.25 * g3), using Newey-West Bartlett weights with 3 lags.
10. Step 5: the variance ratio is VR = LRV / v0, clipped to the range [1, 4].
    Set VR = 1 if v0 is zero or fewer than 12 pseudo-returns are available.
11. Final weights = w_raw(t) / VR. The remaining capital is uninvested cash,
    which earns nothing.
12. Skip any decision date with fewer than 252 daily returns available and hold
    cash.

Implementation notes
* Month-ends in the window are the last session of each calendar month; the
  decision date is the current month-end (also at the engine's forced first
  decision, which is usually not a month-end).
* The "previous 18 month-ends" are the 18 most recent month-ends before t in
  the window; those with fewer than 252 returns up to them are dropped. Each
  pseudo-return runs from m's close to the next month-end's close (the last one
  ends at t).
* v0 uses the unbiased sample variance (ddof=1); g_k is the sum of
  (x_i - xbar)(x_{i-k} - xbar) over available pairs divided by n.
* The covariance is inverted with a linear solve; if S_shrunk is singular the
  pseudo-inverse is used.
* Any missing price inside a needed window means "hold cash" for the current
  estimate, or "skip that month" for a past estimate.
* lookback = 700 sessions covers 253 prices before the oldest of 18 past
  month-ends plus the ~18 months that follow it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
ANNUAL = 252.0
RISK_AVERSION = 5.0
SHRINK = 0.5
GROSS_CAP = 1.5
PAST_MONTHS = 18
MIN_PSEUDO = 12
BARTLETT = (0.75, 0.5, 0.25)
VR_MIN, VR_MAX = 1.0, 4.0


def _raw_weights(rets: np.ndarray) -> np.ndarray | None:
    """Plug-in mean-variance weights from a (252 x N) block of daily returns."""
    if not np.all(np.isfinite(rets)):
        return None
    mu = rets.mean(axis=0) * ANNUAL
    s = np.cov(rets, rowvar=False, ddof=1) * ANNUAL
    s_shrunk = SHRINK * s + (1.0 - SHRINK) * np.diag(np.diag(s))
    try:
        w = np.linalg.solve(s_shrunk, mu) / RISK_AVERSION
    except np.linalg.LinAlgError:
        w = np.linalg.pinv(s_shrunk) @ mu / RISK_AVERSION
    if not np.all(np.isfinite(w)):
        return None
    gross = float(np.abs(w).sum())
    if gross > GROSS_CAP:
        w = w * (GROSS_CAP / gross)
    return w


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices[self.universe].to_numpy(dtype=float)
        rets = px[1:] / px[:-1] - 1.0          # rets[i - 1] is the return into row i
        n = len(px)
        flat = {t: 0.0 for t in self.universe}

        def raw_at(p: int) -> np.ndarray | None:
            if p < WINDOW:                       # need 252 returns up to row p
                return None
            return _raw_weights(rets[p - WINDOW:p])

        w_now = raw_at(n - 1)
        if w_now is None:
            return flat

        # Month-end row positions: last session of each calendar month; t is the last.
        periods = prices.index.to_period("M")
        pos = pd.Series(np.arange(n), index=prices.index).groupby(periods).last()
        ends = [int(p) for p in pos.to_numpy()]
        ends[-1] = n - 1

        past = ends[:-1][-PAST_MONTHS:]
        nxt = ends[1:][-PAST_MONTHS:] if past else []
        pseudo = []
        for m, m_next in zip(past, nxt):
            w_m = raw_at(m)
            if w_m is None:
                continue
            r = px[m_next] / px[m] - 1.0
            if not np.all(np.isfinite(r)):
                continue
            pseudo.append(float(w_m @ r))

        vr = 1.0
        x = np.array(pseudo)
        if len(x) >= MIN_PSEUDO:
            v0 = float(np.var(x, ddof=1))
            if v0 > 0.0:
                d = x - x.mean()
                k_n = len(x)
                lrv = v0
                for k, b in enumerate(BARTLETT, start=1):
                    g = float((d[k:] * d[:-k]).sum()) / k_n
                    lrv += 2.0 * b * g
                vr = min(max(lrv / v0, VR_MIN), VR_MAX)

        final = w_now / vr
        return {t: float(final[i]) for i, t in enumerate(self.universe)}
