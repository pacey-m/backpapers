"""Weekly momentum screen with mean-variance weights on S&P 500 stocks.

Paper: Chen, S. (2025), "Momentum-Driven Mean-Variance Optimization Strategy
for Large-Cap U.S. Stocks", Advances in Economics, Management and Political
Sciences. doi:10.54254/2754-1169/2025.lh25530

Rules (meta.json "rules"):
1. Decide on the last session of each week, using the adjusted closes of the
   S&P 500 members on that date. Drop stocks with missing data in the lookback
   window.
2. Momentum score = total return from 126 sessions ago to 5 sessions ago (skip
   the most recent week), i.e. close[t-5]/close[t-126]-1.
3. Select the 15 stocks with the highest momentum score.
4. Estimate expected returns as each selected stock's mean daily return over
   the last 126 sessions, and the covariance matrix from the daily returns of
   the last 252 sessions, shrunk 50% towards its diagonal (to keep it well
   conditioned).
5. Find long-only weights summing to 1 that maximise mu'w - (risk_aversion/2) *
   w'Sw, using risk_aversion = 5 on annualised quantities (mu x 252, S x 252).
   Solve by projected gradient ascent on the simplex with 500 iterations,
   deterministic start at equal weights.
6. Cap each weight at 20% (re-normalise the excess among uncapped names
   iteratively). If the optimisation fails, use equal weights.
7. Hold the resulting weights until the next weekly decision. Gross exposure is
   100%, no shorts, no leverage.

Implementation notes
* The lookback window is the last 253 rows (252 daily returns). A stock is
  eligible only if it has a positive, non-missing close on every one of those
  rows (the extraction notes: full data over the 252-session window).
* close[t] is the last row, so close[t-5] is row -6 and close[t-126] row -127.
* Ties in the momentum score are broken by ticker (alphabetical).
* The step size of the gradient ascent is not specified; we use the standard
  1/L with L = risk_aversion * largest eigenvalue of the annualised shrunk
  covariance (the Lipschitz constant of the gradient). Projection onto the
  simplex uses the usual sort-based Euclidean projection.
* Cap loop: weights above 20% are set to 20% and the excess is redistributed
  among uncapped names in proportion to their weights (equally if their weights
  are all zero), repeated until none exceeds the cap.
* "Optimisation fails" = non-finite inputs or outputs, or a non-positive step
  constant; then equal weights over the selected names are used.
* If fewer than 5 stocks were eligible (20% cap infeasible) the selected names
  get equal weights; with ~500 members this does not happen in practice.
* The engine's forced first decision is not a week-end; it is treated the same.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_ROWS = 253          # 252 daily returns
MOM_START = 126            # close[t-126]
MOM_SKIP = 5               # close[t-5]
N_SELECT = 15
MU_WINDOW = 126
COV_WINDOW = 252
SHRINK = 0.5
RISK_AVERSION = 5.0
ANNUAL = 252.0
N_ITER = 500
CAP = 0.20


def _project_simplex(v: np.ndarray) -> np.ndarray:
    """Euclidean projection of v onto {w >= 0, sum(w) = 1}."""
    n = v.size
    u = np.sort(v)[::-1]
    css = np.cumsum(u) - 1.0
    idx = np.arange(1, n + 1)
    cond = u - css / idx > 0
    rho = int(idx[cond][-1])
    theta = css[rho - 1] / rho
    return np.maximum(v - theta, 0.0)


def _optimise(mu: np.ndarray, cov: np.ndarray) -> np.ndarray | None:
    n = mu.size
    if not (np.all(np.isfinite(mu)) and np.all(np.isfinite(cov))):
        return None
    lmax = float(np.max(np.linalg.eigvalsh(cov)))
    lip = RISK_AVERSION * lmax
    if not np.isfinite(lip) or lip <= 0.0:
        return None
    step = 1.0 / lip
    w = np.full(n, 1.0 / n)
    for _ in range(N_ITER):
        grad = mu - RISK_AVERSION * (cov @ w)
        w = _project_simplex(w + step * grad)
    if not np.all(np.isfinite(w)) or w.sum() <= 0.0:
        return None
    return w / w.sum()


def _apply_cap(w: np.ndarray) -> np.ndarray:
    w = w.copy()
    capped = np.zeros(w.size, dtype=bool)
    while np.any(w > CAP + 1e-12):
        over = w > CAP
        excess = float(np.sum(w[over] - CAP))
        w[over] = CAP
        capped |= over
        free = ~capped
        if not np.any(free):
            break
        base = w[free].sum()
        if base > 0.0:
            w[free] = w[free] + excess * w[free] / base
        else:
            w[free] = w[free] + excess / free.sum()
    return w


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW_ROWS:
            return {}
        window = prices.iloc[-WINDOW_ROWS:]
        ok = window.notna().all() & (window > 0).all()
        window = window.loc[:, ok[ok].index]
        if window.shape[1] == 0:
            return {}
        window = window.reindex(columns=sorted(window.columns))

        score = window.iloc[-1 - MOM_SKIP] / window.iloc[-1 - MOM_START] - 1.0
        score = score[np.isfinite(score.to_numpy(dtype=float))]
        if score.empty:
            return {}
        chosen = list(score.sort_values(ascending=False, kind="mergesort").index[:N_SELECT])
        n = len(chosen)

        rets = window[chosen].pct_change().iloc[1:].to_numpy(dtype=float)
        mu = rets[-MU_WINDOW:].mean(axis=0) * ANNUAL
        sample = np.atleast_2d(np.cov(rets[-COV_WINDOW:], rowvar=False))
        cov = (SHRINK * sample + (1.0 - SHRINK) * np.diag(np.diag(sample))) * ANNUAL

        equal = np.full(n, 1.0 / n)
        if n * CAP < 1.0:
            w = equal
        else:
            opt = _optimise(mu, cov)
            w = _apply_cap(opt) if opt is not None else equal
            if not np.all(np.isfinite(w)):
                w = equal

        return {t: float(x) for t, x in zip(chosen, w) if x > 0.0}
