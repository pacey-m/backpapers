"""Static Nested Clustered Optimization (NCO) on a multi-asset ETF set.

Paper: Supriadi and Siswoyo, B. (2026), "Market Regime-Based Multi-Asset
Portfolio Optimization Using Nested Clustered Optimization for Tactical Asset
Allocation", arXiv:2610.27751.

Rules (meta.json "rules"):
1. Universe: EEM, TLT, GLD, UUP, DBC. Long-only, fully invested, no cash and no
   leverage (weights sum to 1).
2. At each month-end session, take the last 504 daily sessions of adjusted
   closes (about 24 months) and compute daily simple returns.
3. Estimate the covariance matrix from those returns, then shrink it toward its
   constant-correlation target with intensity 0.2. Derive the correlation
   matrix C from the shrunk covariance.
4. Distance d_ij = sqrt(0.5*(1 - C_ij)). Run average-linkage (UPGMA)
   agglomerative clustering on d, written in plain numpy.
5. Choose the number of clusters M in 2..4 that maximises the mean silhouette
   score on d. If silhouette is undefined, use M=2.
6. Within each cluster, solve the long-only minimum-variance problem on the
   cluster's covariance (weights >= 0, summing to 1). Use projected gradient
   descent on the simplex for 500 iterations, deterministic, starting from
   equal weights. A single-asset cluster has weight 1.
7. Build the cluster return covariance as W^T Sigma W, where W holds the
   intra-cluster weights. Solve the long-only minimum-variance problem across
   clusters the same way.
8. Final asset weight = inter-cluster weight x intra-cluster weight. Set these
   as target weights, held until the next month-end.
9. The strategy is always fully invested.

Implementation notes
* 504 closes give 503 daily simple returns; the sample covariance uses ddof=1.
* Constant-correlation target: F_ii = S_ii, F_ij = rbar * sqrt(S_ii * S_jj),
  with rbar the mean off-diagonal sample correlation. Shrunk = 0.8*S + 0.2*F.
  The shrunk covariance is the Sigma used in steps 6 and 7.
* UPGMA merges, at each step, the pair of clusters with the smallest mean
  pairwise distance between their members (ties: first pair in index order).
  Cutting the tree into M clusters is the state after n - M merges.
* Silhouette: a singleton point scores 0 (the usual convention); a point with
  max(a, b) = 0 scores 0. Ties in mean silhouette go to the smaller M; if every
  score is non-finite, M = 2.
* Projected gradient: gradient 2*Sigma*w, step 1/(2*largest eigenvalue), and the
  sort-based Euclidean projection onto the simplex. A degenerate covariance
  (non-finite or non-positive largest eigenvalue) gives equal weights.
* With fewer than 504 sessions in the window the strategy returns None (no
  trade); the engine normally fills the full lookback before the first decision.
* The forced first decision (not a month-end) uses the latest 504 sessions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 504
SHRINK = 0.2
M_RANGE = (2, 3, 4)
ITERATIONS = 500


def _project_simplex(v: np.ndarray) -> np.ndarray:
    u = np.sort(v)[::-1]
    css = np.cumsum(u)
    j = np.arange(1, len(v) + 1)
    cond = u - (css - 1.0) / j > 0
    rho = int(np.nonzero(cond)[0][-1])
    theta = (css[rho] - 1.0) / (rho + 1.0)
    return np.maximum(v - theta, 0.0)


def _min_variance(cov: np.ndarray) -> np.ndarray:
    n = cov.shape[0]
    w = np.full(n, 1.0 / n)
    if n == 1:
        return np.array([1.0])
    if not np.all(np.isfinite(cov)):
        return w
    lam_max = float(np.max(np.linalg.eigvalsh(0.5 * (cov + cov.T))))
    if not np.isfinite(lam_max) or lam_max <= 0.0:
        return w
    step = 1.0 / (2.0 * lam_max)
    for _ in range(ITERATIONS):
        w = _project_simplex(w - step * 2.0 * cov @ w)
    return w


def _upgma(d: np.ndarray, m: int) -> list[list[int]]:
    clusters = [[i] for i in range(d.shape[0])]
    while len(clusters) > m:
        best = None
        for a in range(len(clusters)):
            for b in range(a + 1, len(clusters)):
                val = float(d[np.ix_(clusters[a], clusters[b])].mean())
                if best is None or val < best[0]:
                    best = (val, a, b)
        _, a, b = best
        clusters[a] = sorted(clusters[a] + clusters[b])
        del clusters[b]
    return sorted(clusters, key=lambda c: c[0])


def _silhouette(d: np.ndarray, clusters: list[list[int]]) -> float:
    n = d.shape[0]
    label = np.empty(n, dtype=int)
    for k, c in enumerate(clusters):
        label[c] = k
    scores = []
    for i in range(n):
        own = [j for j in clusters[label[i]] if j != i]
        if not own:
            scores.append(0.0)
            continue
        a = float(d[i, own].mean())
        b = min(float(d[i, c].mean()) for k, c in enumerate(clusters) if k != label[i])
        denom = max(a, b)
        scores.append(0.0 if denom <= 0.0 else (b - a) / denom)
    return float(np.mean(scores))


class Strategy(BaseStrategy):
    universe = ["EEM", "TLT", "GLD", "UUP", "DBC"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        window = prices[self.universe].iloc[-WINDOW:]
        if len(window) < WINDOW:
            return None
        rets = window.pct_change().iloc[1:].to_numpy(dtype=float)
        n = len(self.universe)
        equal = {t: 1.0 / n for t in self.universe}
        if not np.all(np.isfinite(rets)):
            return equal

        # Covariance with constant-correlation shrinkage.
        s = np.cov(rets, rowvar=False, ddof=1)
        sd = np.sqrt(np.diag(s))
        if not np.all(sd > 0):
            return equal
        corr = s / np.outer(sd, sd)
        rbar = float(corr[~np.eye(n, dtype=bool)].mean())
        target = rbar * np.outer(sd, sd)
        np.fill_diagonal(target, np.diag(s))
        sigma = (1.0 - SHRINK) * s + SHRINK * target
        ssd = np.sqrt(np.diag(sigma))
        c = np.clip(sigma / np.outer(ssd, ssd), -1.0, 1.0)
        d = np.sqrt(np.clip(0.5 * (1.0 - c), 0.0, None))
        np.fill_diagonal(d, 0.0)

        # Number of clusters by mean silhouette.
        best_m, best_score, best_clusters = 2, None, None
        for m in M_RANGE:
            clusters = _upgma(d, m)
            score = _silhouette(d, clusters)
            if np.isfinite(score) and (best_score is None or score > best_score):
                best_m, best_score, best_clusters = m, score, clusters
        if best_clusters is None:
            best_clusters = _upgma(d, best_m)

        # Intra-cluster minimum variance.
        w_mat = np.zeros((n, len(best_clusters)))
        for k, members in enumerate(best_clusters):
            w_mat[members, k] = _min_variance(sigma[np.ix_(members, members)])

        # Inter-cluster minimum variance.
        inter = _min_variance(w_mat.T @ sigma @ w_mat)
        final = w_mat @ inter
        total = float(final.sum())
        if not np.isfinite(total) or total <= 0.0:
            return equal
        final = final / total
        return {t: float(final[i]) for i, t in enumerate(self.universe)}
