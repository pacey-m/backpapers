"""Graph-embedded downside nested clustered optimisation (12 multi-asset ETFs).

Paper: Supriadi (2026), "Dynamic Spatio-Temporal Graph Attention Networks with
Nested Clustered Optimization for Multi-Asset Portfolios", arXiv:2611.19903.

Rules (meta.json "rules"):
1. Decide at each month-end. Take month-end closing prices (the last session of
   each month) for the 12 ETFs and compute simple monthly returns over the last
   L = 24 months (25 month-end prices).
2. Correlation graph: compute the 12x12 Pearson correlation matrix C of the 24
   monthly returns. Set the adjacency A_ij = 1 if |C_ij| >= 0.30 or i = j,
   otherwise 0. Row-normalise A so that each row sums to 1 (call it P).
3. Embedding (deterministic stand-in for the paper's graph attention network):
   compute Z = P @ C, so each asset's embedding is the average correlation
   profile of its graph neighbours. Normalise each row of Z to unit length.
   Define the angular distance D_ij = sqrt(0.5 * (1 - z_i . z_j)), clipping the
   inner term at 0.
4. Clustering: run agglomerative hierarchical clustering with Ward linkage on D.
   For M = 2, 3 and 4, cut the tree into M clusters and compute the mean
   silhouette score using D as the precomputed distance. Keep the M with the
   highest score; on a tie, take the smallest M.
5. Downside semi-covariance: S_ij = (1/24) * sum over the 24 months of
   min(r_i, 0) * min(r_j, 0). Add 1e-8 to the diagonal for numerical stability.
6. Stage 1 (within clusters): for each cluster, find long-only weights u
   (summing to 1 over the cluster's members) that minimise u' S_m u, where S_m
   is the cluster's sub-block of S. A single-asset cluster gets u = 1.
7. Stage 2 (across clusters): build the N x M matrix W_intra holding each
   cluster's u in its column. Compute S_cl = W_intra' S W_intra and
   mu_cl = W_intra' mu, where mu is each asset's mean monthly return over the
   24 months. Find cluster weights v that minimise
   0.5 * v' S_cl v - gamma * v' mu_cl with gamma = 0.1, subject to sum(v) = 1
   and 0.10 <= v_m <= 0.60.
8. Composite weights: w_raw_i = v_c(i) * u_i. Cap each asset at 0.25: clip any
   weight above 0.25 and spread the excess pro rata over the assets still below
   the cap, repeating until no weight exceeds 0.25.
9. Turnover smoothing: w_t = 0.65 * w_raw + 0.35 * w_{t-1}, where w_{t-1} is the
   previous month's final target. At the first decision, w_t = w_raw.
10. The portfolio is long-only and fully invested: weights sum to 1.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest row (at the engine's forced first decision,
  which is not a month-end, the latest close stands in for it).
* Ward linkage is implemented with the Lance-Williams update on squared
  distances (as scipy does with D as input). Merge ties are broken by the lowest
  cluster indices. Silhouette: s = 0 for a point in a singleton cluster.
* QPs are solved by projected gradient (2000 iterations, equal-weight start).
  Stage 1 minimises 0.5 * u' S_m u (same minimiser as u' S_m u) with step
  1 / lambda_max(S_m) and the sort-based simplex projection. Stage 2 uses step
  1 / (lambda_max(S_cl) + 1e-12) and a projection onto {sum = 1, 0.10..0.60} by
  bisection on the shift theta. A zero eigenvalue gives step 1.
* Cap redistribution is pro rata to the current weights of assets below the cap;
  if those weights are all zero, the excess is spread equally among them.
* The strategy keeps no state, so w_{t-1} is rebuilt by re-running the monthly
  chain over every month-end in the window that has 25 month-end prices (about
  8 months with lookback = 700). The chain's start differs from the live start,
  but its influence decays as 0.35^k (< 0.1% after 7 months). When nothing is
  held (the first decision), w_t = w_raw as rule 9 says.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

L_MONTHS = 24
CORR_THRESHOLD = 0.30
M_CHOICES = (2, 3, 4)
DIAG_EPS = 1e-8
GAMMA = 0.1
V_MIN, V_MAX = 0.10, 0.60
ASSET_CAP = 0.25
SMOOTH_NEW = 0.65
N_ITER = 2000


def _proj_simplex(x: np.ndarray) -> np.ndarray:
    n = len(x)
    s = np.sort(x)[::-1]
    css = np.cumsum(s) - 1.0
    idx = np.arange(1, n + 1)
    cond = s - css / idx > 0
    rho = int(np.nonzero(cond)[0][-1])
    theta = css[rho] / (rho + 1.0)
    return np.maximum(x - theta, 0.0)


def _proj_box_sum(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    a, b = float(x.min()) - hi, float(x.max()) - lo
    for _ in range(200):
        theta = 0.5 * (a + b)
        if np.clip(x - theta, lo, hi).sum() > 1.0:
            a = theta
        else:
            b = theta
    return np.clip(x - 0.5 * (a + b), lo, hi)


def _step(mat: np.ndarray, add: float = 0.0) -> float:
    lam = float(np.linalg.eigvalsh(mat).max()) + add
    return 1.0 / lam if lam > 0.0 else 1.0


def _ward_merges(d: np.ndarray) -> list[tuple[int, int]]:
    n = d.shape[0]
    d2 = d ** 2
    size = {i: 1 for i in range(n)}
    members = {i: i for i in range(n)}  # cluster id -> representative slot
    active = list(range(n))
    merges = []
    for _ in range(n - 1):
        best, bi, bj = np.inf, -1, -1
        for ii in range(len(active)):
            for jj in range(ii + 1, len(active)):
                i, j = active[ii], active[jj]
                if d2[i, j] < best:
                    best, bi, bj = d2[i, j], i, j
        ni, nj = size[bi], size[bj]
        for k in active:
            if k in (bi, bj):
                continue
            nk = size[k]
            new = ((ni + nk) * d2[k, bi] + (nj + nk) * d2[k, bj] - nk * d2[bi, bj]) / (ni + nj + nk)
            d2[k, bi] = d2[bi, k] = new
        size[bi] = ni + nj
        active.remove(bj)
        merges.append((bi, bj))
    del members
    return merges


def _cut(merges: list[tuple[int, int]], n: int, m: int) -> np.ndarray:
    parent = list(range(n))

    def find(i: int) -> int:
        while parent[i] != i:
            i = parent[i]
        return i

    for i, j in merges[: n - m]:
        parent[find(j)] = find(i)
    roots = [find(i) for i in range(n)]
    order: dict[int, int] = {}
    for r in roots:
        if r not in order:
            order[r] = len(order)
    return np.array([order[r] for r in roots])


def _silhouette(d: np.ndarray, labels: np.ndarray) -> float:
    n = len(labels)
    k = int(labels.max()) + 1
    s = np.zeros(n)
    for i in range(n):
        own = labels == labels[i]
        if own.sum() <= 1:
            continue
        a = d[i, own].sum() / (own.sum() - 1)
        b = min(d[i, labels == c].mean() for c in range(k) if c != labels[i])
        den = max(a, b)
        s[i] = (b - a) / den if den > 0 else 0.0
    return float(s.mean())


def _cap(w: np.ndarray) -> np.ndarray:
    w = w.copy()
    for _ in range(100):
        over = w > ASSET_CAP + 1e-12
        if not over.any():
            break
        excess = float((w[over] - ASSET_CAP).sum())
        w[over] = ASSET_CAP
        below = w < ASSET_CAP - 1e-12
        if not below.any():
            break
        base = w[below].sum()
        if base > 0:
            w[below] += excess * w[below] / base
        else:
            w[below] += excess / below.sum()
    return w


def _raw_weights(month_prices: np.ndarray) -> np.ndarray:
    rets = month_prices[1:] / month_prices[:-1] - 1.0
    n = rets.shape[1]
    corr = np.nan_to_num(np.corrcoef(rets, rowvar=False))
    np.fill_diagonal(corr, 1.0)
    adj = ((np.abs(corr) >= CORR_THRESHOLD) | np.eye(n, dtype=bool)).astype(float)
    p = adj / adj.sum(axis=1, keepdims=True)
    z = p @ corr
    norms = np.linalg.norm(z, axis=1, keepdims=True)
    z = z / np.where(norms > 0, norms, 1.0)
    dist = np.sqrt(np.clip(0.5 * (1.0 - z @ z.T), 0.0, None))
    np.fill_diagonal(dist, 0.0)

    merges = _ward_merges(dist)
    best_labels, best_score = None, -np.inf
    for m in M_CHOICES:
        labels = _cut(merges, n, m)
        score = _silhouette(dist, labels)
        if score > best_score:
            best_labels, best_score = labels, score
    labels = best_labels
    k = int(labels.max()) + 1

    neg = np.minimum(rets, 0.0)
    semi = neg.T @ neg / rets.shape[0] + DIAG_EPS * np.eye(n)
    mu = rets.mean(axis=0)

    w_intra = np.zeros((n, k))
    for c in range(k):
        idx = np.nonzero(labels == c)[0]
        if len(idx) == 1:
            w_intra[idx, c] = 1.0
            continue
        sm = semi[np.ix_(idx, idx)]
        step = _step(sm)
        u = np.full(len(idx), 1.0 / len(idx))
        for _ in range(N_ITER):
            u = _proj_simplex(u - step * (sm @ u))
        w_intra[idx, c] = u

    s_cl = w_intra.T @ semi @ w_intra
    mu_cl = w_intra.T @ mu
    step = _step(s_cl, 1e-12)
    v = np.full(k, 1.0 / k)
    for _ in range(N_ITER):
        v = _proj_box_sum(v - step * (s_cl @ v - GAMMA * mu_cl), V_MIN, V_MAX)

    w = w_intra @ v
    w = w / w.sum()
    return _cap(w)


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "EEM", "IEF", "TLT", "HYG", "LQD", "GLD", "DBC", "VNQ", "UUP", "SHV"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        px = prices[self.universe]
        month_end = px.groupby(px.index.to_period("M")).last().dropna().to_numpy(dtype=float)
        n_rows = L_MONTHS + 1
        if len(month_end) < n_rows:
            return None
        last = len(month_end) - 1
        if not ctx.holdings:
            w = _raw_weights(month_end[last - L_MONTHS:last + 1])
        else:
            w = None
            for k in range(L_MONTHS, last + 1):
                raw = _raw_weights(month_end[k - L_MONTHS:k + 1])
                w = raw if w is None else SMOOTH_NEW * raw + (1.0 - SMOOTH_NEW) * w
        w = np.clip(np.nan_to_num(w), 0.0, None)
        w = w / w.sum()
        return {t: float(x) for t, x in zip(self.universe, w)}
