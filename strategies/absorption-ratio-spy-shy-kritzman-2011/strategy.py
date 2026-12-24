"""Absorption Ratio Systemic-Risk Switch (Equity vs Treasuries).

Paper: Kritzman, M. P., Li, Y., Page, S. and Rigobon, R. (2011), "Principal
Components as a Measure of Systemic Risk", The Journal of Portfolio Management
37(4), 112-126. doi:10.3905/jpm.2011.37.4.112

Rules (meta.json "rules"):
1. Signal universe: the nine sector ETFs XLB, XLE, XLF, XLI, XLK, XLP, XLU,
   XLV, XLY. SPY is traded and IEF is the safe asset; all weights on sector
   ETFs are 0.
2. Each day compute daily simple returns of the nine sectors over the last 500
   sessions (use fewer if not available, minimum 250).
3. Compute the correlation matrix of those returns and its eigenvalues. The
   absorption ratio AR = sum of the 2 largest eigenvalues / sum of all
   eigenvalues (the matrix has 9 eigenvalues, about a quarter of 9, rounded
   to 2).
4. Smooth AR as its mean over the last 15 sessions (AR15). Compute AR250 =
   mean and standard deviation of the daily AR values over the last 250
   sessions (recompute daily AR for each of those days using a rolling
   500-session window where history permits; otherwise use the shorter window
   of at least 250).
5. Standardised shift = (AR15 - mean of AR over the last 250 sessions) /
   standard deviation of AR over the last 250 sessions.
6. If the shift is above +1, hold 100% IEF (risk-off). If the shift is below
   -1, hold 100% SPY. Otherwise keep the previous position (no change). The
   first day with an undefined signal holds 100% SPY.
7. Expected to be in IEF a modest fraction of time, roughly 15-25%. Decisions
   are made on the close and trade at the next session's close.

Implementation notes
* lookback = 700 prices -> 699 daily returns. The 250 daily AR values end on
  the last 250 sessions; each uses the trailing 500 returns where available and
  otherwise all returns available up to that day (the earliest has 450, so the
  250-return minimum always holds with full history). The extraction notes
  suggested shortening every window to 250; rule 4 explicitly allows a shorter
  window only where history does not permit 500, so we follow the rule.
* Rolling correlation matrices are built from cumulative sums of returns and
  outer products, then all 250 eigen-decompositions are done at once with
  numpy.linalg.eigvalsh.
* The standard deviation of the 250 AR values is the sample one (ddof=1).
* "Keep the previous position" is read from ctx.holdings: return None. If
  nothing is held (the first decision) and the signal is neutral or undefined,
  buy 100% SPY. If the signal's target is already the sole holding, return
  None so the position is not re-traded.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
RISK = "SPY"
SAFE = "IEF"
WINDOW = 500        # returns per correlation matrix
MIN_WINDOW = 250    # minimum returns per correlation matrix
N_EIGEN = 2         # eigenvalues in the numerator of AR
SMOOTH = 15         # AR15
AR_HIST = 250       # AR values for mean / std
THRESHOLD = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU",
                "XLV", "XLY", "IEF"]
    rebalance = "D"
    lookback = 700

    def _shift(self, prices: pd.DataFrame) -> float | None:
        rets = prices[SECTORS].pct_change().iloc[1:].to_numpy(dtype=float)
        n = len(rets)
        if n < AR_HIST + MIN_WINDOW - 1 or not np.isfinite(rets).all():
            return None
        ends = np.arange(n - AR_HIST, n)
        starts = np.maximum(0, ends - WINDOW + 1)
        lengths = (ends - starts + 1).astype(float)

        k = len(SECTORS)
        cs = np.vstack([np.zeros((1, k)), np.cumsum(rets, axis=0)])
        outer = rets[:, :, None] * rets[:, None, :]
        cxx = np.concatenate([np.zeros((1, k, k)), np.cumsum(outer, axis=0)])
        sx = cs[ends + 1] - cs[starts]
        sxx = cxx[ends + 1] - cxx[starts]
        cov = sxx - sx[:, :, None] * sx[:, None, :] / lengths[:, None, None]
        var = np.diagonal(cov, axis1=1, axis2=2)
        if not (var > 0).all():
            return None
        sd = np.sqrt(var)
        corr = cov / (sd[:, :, None] * sd[:, None, :])
        eig = np.linalg.eigvalsh(corr)  # ascending
        ar = eig[:, -N_EIGEN:].sum(axis=1) / eig.sum(axis=1)
        if not np.isfinite(ar).all():
            return None
        std = float(np.std(ar, ddof=1))
        if not std > 0:
            return None
        return (float(ar[-SMOOTH:].mean()) - float(ar.mean())) / std

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        shift = self._shift(prices)
        held = {t for t, w in ctx.holdings.items() if w != 0.0}

        if shift is not None and shift > THRESHOLD:
            target = SAFE
        elif shift is not None and shift < -THRESHOLD:
            target = RISK
        elif not held:
            target = RISK   # first day / no position: hold SPY
        else:
            return None     # keep previous position

        if held == {target}:
            return None
        other = SAFE if target == RISK else RISK
        return {target: 1.0, other: 0.0}
