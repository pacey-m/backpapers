"""Downside Nested Clustered Optimization multi-asset ETF allocation (ST-GAT-NCO proxy).

Paper: Supriadi (2026), "Dynamic Spatio-Temporal Graph Attention Networks with
Nested Clustered Optimization for Multi-Asset Portfolios", arXiv:2611.19903.

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, EEM, IEF, TLT, HYG, LQD, GLD, DBC, VNQ, UUP, SHV.
   Rebalance at each month-end close.
2. Compute monthly simple returns from month-end closes. Use the trailing 24
   months (L=24); do not trade until 24 months are available.
3. Distance: compute the 24-month Pearson correlation matrix C of monthly
   returns and set D_ij = sqrt(0.5*(1 - C_ij)). Take each asset's row of D as
   its feature vector and L2-normalise it (stand-in for the learned
   unit-hypersphere embedding). Recompute D_ij = sqrt(0.5*(1 - z_i.z_j)) from
   the normalised vectors.
4. Clustering: agglomerative Ward-linkage clustering on this distance matrix,
   cutting the tree into M clusters. Choose M in {2,3,4} by the highest mean
   silhouette score.
5. Downside semi-covariance: Sigma_ij = (1/24) * sum over the 24 months of
   min(R_i,0)*min(R_j,0).
6. Stage 1: within each cluster, find long-only weights summing to 1 that
   minimise u'Sigma_m u, with each final asset weight at most 0.25. Use
   projected gradient descent or any deterministic solver. Fall back to inverse
   semi-variance weights if the solver fails.
7. Stage 2: build W_intra (N x M) of the Stage 1 weights,
   Sigma_cl = W_intra' Sigma W_intra, and find cluster weights v on the simplex
   that minimise 0.5*v'Sigma_cl*v (gamma = 0), with 0.10 <= v_m <= 0.60. If
   M*0.10 > 1 or M*0.60 < 1 the bounds are infeasible, so relax them.
   Raw weight of asset i = v_cluster(i) * u_i.
8. Cap every raw weight at 0.25 and redistribute the excess pro rata to
   uncapped assets, repeating until no weight exceeds the cap.
9. Turnover smoothing: target w_t = 0.65*w_raw + 0.35*w_{t-1}. On the first
   rebalance, w_{t-1} is the raw weight. Weights are long-only and sum to 1.
   The 0.25 cap holds after smoothing.
10. Hold the targets until the next month-end.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  first (partial) month of the window is dropped. The decision date's close is
  the latest "month-end" (on the engine's forced first decision, which is not a
  month-end, the latest close stands in for it).
* Ward linkage uses the Lance-Williams update (as in scipy's "ward" on a
  distance matrix). Ties are broken by lowest index (pair and M). Clusters are
  labelled by their lowest member index. Silhouette of a singleton point is 0.
* Stage 1 is solved on the plain simplex (u >= 0, sum 1); the "final asset
  weight at most 0.25" constraint applies to final weights v*u and is enforced
  by the rule-8 cap (a per-asset u <= 0.25 is infeasible for clusters of fewer
  than 4 assets). Fallback: inverse semi-variance weights if the solution is
  not finite.
* Both stages use projected gradient descent with a fixed number of
  iterations, step 1/Lipschitz constant, and an exact bisection projection onto
  the bounded simplex.
* w_{t-1}: the strategy keeps no state, so the previous weights are read from
  ctx.holdings (the portfolio held at the decision, i.e. last month's target
  after drift), renormalised to sum 1. With no holdings (first rebalance)
  w_{t-1} = w_raw. Because drift can push a held weight slightly above 0.25,
  the rule-8 cap is applied once more after smoothing so the 0.25 cap holds.
* lookback = 600 sessions (about 28 months) always holds 25 complete
  month-ends, i.e. 24 monthly returns.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

L_MONTHS = 24
M_CHOICES = (2, 3, 4)
CAP = 0.25
V_LO = 0.10
V_HI = 0.60
ALPHA = 0.65          # weight on the new raw allocation
PGD_ITERS = 1000
BISECT_ITERS = 100


def _project(y: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """Euclidean projection onto {sum = 1, lo <= x <= hi} by bisection on the shift."""
    a = float(y.min()) - hi - 1.0   # all at hi -> sum >= 1
    b = float(y.max()) - lo + 1.0   # all at lo -> sum <= 1
    for _ in range(BISECT_ITERS):
        tau = 0.5 * (a + b)
        if np.clip(y - tau, lo, hi).sum() > 1.0:
            a = tau
        else:
            b = tau
    x = np.clip(y - 0.5 * (a + b), lo, hi)
    return x / x.sum()


def _pgd(S: np.ndarray, lo: float, hi: float, scale: float) -> np.ndarray:
    """Minimise scale * x'Sx on the bounded simplex by projected gradient descent."""
    n = S.shape[0]
    if n == 1:
        return np.ones(1)
    x = _project(np.full(n, 1.0 / n), lo, hi)
    lip = 2.0 * scale * float(np.linalg.eigvalsh(S).max())
    if not np.isfinite(lip) or lip <= 0.0:
        return x
    step = 1.0 / lip
    for _ in range(PGD_ITERS):
        x = _project(x - step * 2.0 * scale * (S @ x), lo, hi)
    return x


def _inverse_semivar(S: np.ndarray) -> np.ndarray:
    d = np.diag(S).copy()
    if np.any(d <= 0.0):
        w = (d <= 0.0).astype(float)
    else:
        w = 1.0 / d
    return w / w.sum()


def _ward_partitions(D: np.ndarray) -> dict[int, np.ndarray]:
    """Ward agglomeration; returns {M: labels} for M in M_CHOICES."""
    n = D.shape[0]
    d = D.copy()
    members = {i: [i] for i in range(n)}
    out: dict[int, np.ndarray] = {}
    while len(members) > 1:
        active = sorted(members)
        best, pair = np.inf, (active[0], active[1])
        for ia, a in enumerate(active):
            for b in active[ia + 1:]:
                if d[a, b] < best:
                    best, pair = d[a, b], (a, b)
        a, b = pair
        sa, sb = len(members[a]), len(members[b])
        for k in active:
            if k in (a, b):
                continue
            sk = len(members[k])
            val = ((sk + sa) * d[k, a] ** 2 + (sk + sb) * d[k, b] ** 2
                   - sk * d[a, b] ** 2) / (sa + sb + sk)
            d[k, a] = d[a, k] = np.sqrt(max(val, 0.0))
        members[a] = sorted(members[a] + members[b])
        del members[b]
        if len(members) in M_CHOICES:
            labels = np.empty(n, dtype=int)
            for lab, key in enumerate(sorted(members, key=lambda c: members[c][0])):
                labels[members[key]] = lab
            out[len(members)] = labels
    return out


def _silhouette(D: np.ndarray, labels: np.ndarray) -> float:
    n = len(labels)
    m = int(labels.max()) + 1
    s = np.zeros(n)
    for i in range(n):
        own = labels == labels[i]
        if own.sum() <= 1:
            continue
        a = D[i, own].sum() / (own.sum() - 1)
        b = min(D[i, labels == c].mean() for c in range(m) if c != labels[i])
        denom = max(a, b)
        s[i] = (b - a) / denom if denom > 0.0 else 0.0
    return float(s.mean())


def _cap(w: np.ndarray, cap: float) -> np.ndarray:
    w = w / w.sum()
    for _ in range(len(w) + 1):
        over = w > cap + 1e-12
        if not over.any():
            break
        excess = float((w[over] - cap).sum())
        w = np.where(over, cap, w)
        free = w < cap - 1e-12
        base = w[free].sum()
        if base > 0.0:
            w[free] += excess * w[free] / base
        else:
            w[free] += excess / free.sum()
    return np.minimum(w, cap)


def _correlation(R: np.ndarray) -> np.ndarray:
    X = R - R.mean(axis=0)
    sd = np.sqrt((X ** 2).sum(axis=0))
    with np.errstate(divide="ignore", invalid="ignore"):
        C = (X.T @ X) / np.outer(sd, sd)
    C = np.where(np.isfinite(C), C, 0.0)
    np.fill_diagonal(C, 1.0)
    return np.clip(C, -1.0, 1.0)


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "EEM", "IEF", "TLT", "HYG",
                "LQD", "GLD", "DBC", "VNQ", "UUP", "SHV"]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        tickers = list(self.universe)
        month_end = prices[tickers].groupby(prices.index.to_period("M")).last().iloc[1:]
        rets = month_end.pct_change().iloc[1:]
        if len(rets) < L_MONTHS:
            return None
        R = rets.iloc[-L_MONTHS:].to_numpy(dtype=float)
        if not np.isfinite(R).all():
            return None
        n = len(tickers)

        # Distance on L2-normalised correlation-distance rows
        D0 = np.sqrt(np.clip(0.5 * (1.0 - _correlation(R)), 0.0, None))
        norms = np.linalg.norm(D0, axis=1, keepdims=True)
        Z = D0 / np.where(norms > 0.0, norms, 1.0)
        D = np.sqrt(np.clip(0.5 * (1.0 - Z @ Z.T), 0.0, None))
        np.fill_diagonal(D, 0.0)

        # Ward clustering, M by highest silhouette (ties -> lowest M)
        parts = _ward_partitions(D)
        best_m, best_s = M_CHOICES[0], -np.inf
        for m in M_CHOICES:
            sc = _silhouette(D, parts[m])
            if sc > best_s:
                best_m, best_s = m, sc
        labels = parts[best_m]

        # Downside semi-covariance
        neg = np.minimum(R, 0.0)
        sigma = neg.T @ neg / L_MONTHS

        # Stage 1: intra-cluster minimum semi-variance
        W_intra = np.zeros((n, best_m))
        for c in range(best_m):
            idx = np.flatnonzero(labels == c)
            S_m = sigma[np.ix_(idx, idx)]
            u = _pgd(S_m, 0.0, 1.0, 1.0)
            if not np.isfinite(u).all() or u.sum() <= 0.0:
                u = _inverse_semivar(S_m)
            W_intra[idx, c] = u / u.sum()

        # Stage 2: inter-cluster minimum variance with bounds
        sigma_cl = W_intra.T @ sigma @ W_intra
        lo, hi = V_LO, V_HI
        if best_m * lo > 1.0 or best_m * hi < 1.0:
            lo, hi = min(lo, 1.0 / best_m), max(hi, 1.0 / best_m)
        v = _pgd(sigma_cl, lo, hi, 0.5)
        raw = _cap(W_intra @ v, CAP)

        # Turnover smoothing with last month's weights (from holdings)
        prev = np.array([max(float(ctx.holdings.get(t, 0.0)), 0.0) for t in tickers])
        if prev.sum() > 0.0:
            prev = prev / prev.sum()
            target = _cap(ALPHA * raw + (1.0 - ALPHA) * prev, CAP)
        else:
            target = raw
        target = target / target.sum()
        return {t: float(w) for t, w in zip(tickers, target)}
