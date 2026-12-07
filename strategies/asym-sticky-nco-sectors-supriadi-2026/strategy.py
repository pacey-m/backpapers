"""Downside-risk nested clustered sector allocation with a sticky regime switch.

Paper: Supriadi (2026), "Mitigating Return Drag and Regime Whipsaws in Sector
Rotation: An Asymmetric Downside-Aware Nested Clustered Optimization Framework",
arXiv:2611.05310.

Rules (meta.json "rules"):
1. Rebalance at the last session of each month. Build monthly series from
   month-end closes inside the available history window (about 700 sessions,
   so roughly 33 month-ends): simple monthly returns of the 10 sector ETFs and
   of SPY, the month-end ^VIX level, and the month-end ^IRX level.
2. Monthly target return tau_t = (^IRX close at the end of month t-1) / 100 / 12.
3. Return window: the last 24 monthly returns of the sectors, ending at the
   current month-end. Expected returns mu are the sample means of these 24 returns.
4. Downside semi-covariance: D_it = min(R_it - tau_t, 0),
   Sigma-_ij = (1/24) * sum_t D_it * D_jt. Symmetrise, then add
   max(0, 1e-6 - smallest eigenvalue) times the identity.
5. Clustering: rho_ij = Sigma-_ij / sqrt(Sigma-_ii * Sigma-_jj) (0 if a diagonal
   entry is 0), d_ij = sqrt(0.5 * (1 - rho_ij)). Agglomerative Ward linkage
   (Lance-Williams update) on this distance matrix, cut at 3 clusters.
6. Regime features per month-end: x_t = [SPY monthly return, z-scored VIX
   month-end level] (z-score over all VIX month-end levels in the window).
7. 2-state Gaussian HMM, full covariances, Baum-Welch EM (200 iterations or
   log-likelihood gain < 1e-6), 1e-6 * I added to each covariance. Deterministic
   init: state 0 = months with VIX z at or below the median, state 1 = others;
   A = [[0.9, 0.1], [0.1, 0.9]]; equal initial probabilities. Bull = state with
   the higher SPY-return mean.
8. Sticky matrix, kappa = 0.30: a~_jj = (a_jj + kappa)/(1 + kappa),
   a~_jk = a_jk/(1 + kappa). Forward filter with it; p_bull = (filtered
   probabilities at the latest month-end) @ sticky matrix, Bull entry.
9. Regime update, delta = 0.65: Bull -> Bear if 1 - p_bull >= 0.65; Bear -> Bull
   if p_bull >= 0.65; otherwise keep. The regime at the first decision is Bull.
10. Intra-cluster weights on the simplex (single member -> 1). Bull: minimise
    0.5 w'S w - 1.2 (w'mu - tau_now) + 0.015 sum|w - w_prev|. Bear: minimise
    w'S w + 0.015 sum|w - w_prev|. w_prev = previous weights of the cluster's
    members renormalised within the cluster (equal if they sum to 0 or at the
    first decision); tau_now = current month-end ^IRX / 100 / 12.
11. Inter-cluster weights: cluster return series (24 x 3) = sector returns times
    intra weights; their downside semi-covariance (same tau, PSD fix) and means;
    same regime objective on the simplex without the turnover term.
12. Final weight = intra weight * inter weight, renormalised to sum to 1.
    Long-only, fully invested. SPY, ^VIX and ^IRX always have weight 0.

Implementation notes
* Strategies must be stateless, so the "previous regime" is not stored. It is
  rebuilt on every call by replaying rule 9 over the month-ends in the window:
  the first month-end with 24 sector returns is the "first decision" (Bull);
  each later month-end, up to and including the current one, fits the HMM on
  the features available up to that month-end (VIX z-scored over those levels)
  and applies the update. An HMM fit that degenerates (a state with fewer than
  2 effective observations, or a numerical failure) keeps the previous regime.
* w_prev is read from ctx.holdings (the weights actually held at the decision
  close, i.e. last month's targets after drift). Empty holdings -> equal weights.
* Month-end values are the last close of each calendar month in the window; the
  decision date's close is the latest month-end (also on the engine's forced
  first decision, which is not a month-end).
* QPs: projected gradient (2000 iterations, sort-based simplex projection,
  step = 1/(largest Hessian eigenvalue + 1e-6) clipped to [1e-3, 1e3]); the L1
  term is smoothed as sqrt(x^2 + 1e-10); the best iterate by objective value is
  returned. Intra solves start from w_prev, the inter solve from equal weights.
* Ward linkage uses scipy's Lance-Williams update applied to the given distances;
  ties go to the lowest index pair. Clusters are ordered by their lowest member.
* VIX z-score uses the population standard deviation (ddof = 0); zero spread
  gives z = 0. Covariances in the HMM are maximum-likelihood (divide by weight).
* ^IRX is forward-filled (0 if unavailable); ^VIX is forward- then back-filled.
* If fewer than 25 month-end prices (24 returns) are available for all sectors,
  hold equal weights over the sectors that have a current price.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTORS = ["XLK", "XLF", "XLV", "XLE", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE"]
SIGNALS = ["SPY", "^VIX", "^IRX"]

WINDOW = 24
N_CLUSTERS = 3
KAPPA = 0.30
DELTA = 0.65
GAMMA = 1.2
TURNOVER = 0.015
PSD_EPS = 1e-6
COV_EPS = 1e-6
EM_ITERS = 200
EM_TOL = 1e-6
PG_ITERS = 2000
SMOOTH = 1e-10
STEP_MIN, STEP_MAX = 1e-3, 1e3
INIT_A = np.array([[0.9, 0.1], [0.1, 0.9]])


# ---------------------------------------------------------------- risk model
def _semicov(r: np.ndarray, tau: np.ndarray) -> np.ndarray:
    d = np.minimum(r - tau[:, None], 0.0)
    s = d.T @ d / r.shape[0]
    s = 0.5 * (s + s.T)
    shift = max(0.0, PSD_EPS - float(np.linalg.eigvalsh(s).min()))
    return s + shift * np.eye(s.shape[0])


def _ward_clusters(dist: np.ndarray, k: int) -> list[list[int]]:
    n = dist.shape[0]
    d = dist.copy()
    members = [[i] for i in range(n)]
    active = [True] * n
    for _ in range(max(n - k, 0)):
        best = None
        for i in range(n):
            if not active[i]:
                continue
            for j in range(i + 1, n):
                if active[j] and (best is None or d[i, j] < best[0]):
                    best = (d[i, j], i, j)
        _, i, j = best
        ni, nj = len(members[i]), len(members[j])
        dij = d[i, j]
        for m in range(n):
            if active[m] and m != i and m != j:
                nm = len(members[m])
                val = ((ni + nm) * d[m, i] ** 2 + (nj + nm) * d[m, j] ** 2
                       - nm * dij ** 2) / (ni + nj + nm)
                d[m, i] = d[i, m] = math.sqrt(max(val, 0.0))
        members[i] = members[i] + members[j]
        members[j] = []
        active[j] = False
    return sorted(sorted(members[i]) for i in range(n) if active[i])


def _clusters(s: np.ndarray) -> list[list[int]]:
    diag = np.diag(s).copy()
    n = len(diag)
    rho = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if diag[i] > 0 and diag[j] > 0:
                rho[i, j] = s[i, j] / math.sqrt(diag[i] * diag[j])
    np.fill_diagonal(rho, 1.0)
    dist = np.sqrt(np.clip(0.5 * (1.0 - rho), 0.0, None))
    return _ward_clusters(dist, N_CLUSTERS)


# ---------------------------------------------------------------- optimiser
def _project_simplex(v: np.ndarray) -> np.ndarray:
    n = len(v)
    u = np.sort(v)[::-1]
    css = np.cumsum(u) - 1.0
    idx = np.arange(1, n + 1)
    cond = u - css / idx > 0
    r = idx[cond][-1]
    theta = css[cond][-1] / r
    return np.maximum(v - theta, 0.0)


def _solve(s: np.ndarray, mu: np.ndarray, tau: float, bull: bool,
           w0: np.ndarray, w_prev: np.ndarray | None) -> np.ndarray:
    n = len(mu)
    if n == 1:
        return np.ones(1)
    q = s if bull else 2.0 * s
    lam = float(np.linalg.eigvalsh(q).max())
    step = min(max(1.0 / (lam + 1e-6), STEP_MIN), STEP_MAX)

    def obj(w: np.ndarray) -> float:
        if bull:
            f = 0.5 * w @ s @ w - GAMMA * (w @ mu - tau)
        else:
            f = w @ s @ w
        if w_prev is not None:
            f += TURNOVER * np.sqrt((w - w_prev) ** 2 + SMOOTH).sum()
        return float(f)

    def grad(w: np.ndarray) -> np.ndarray:
        g = s @ w - GAMMA * mu if bull else 2.0 * s @ w
        if w_prev is not None:
            dw = w - w_prev
            g = g + TURNOVER * dw / np.sqrt(dw ** 2 + SMOOTH)
        return g

    w = _project_simplex(w0)
    best, best_f = w, obj(w)
    for _ in range(PG_ITERS):
        w = _project_simplex(w - step * grad(w))
        f = obj(w)
        if f < best_f:
            best, best_f = w, f
    return best


# ---------------------------------------------------------------- HMM
def _log_gauss(x: np.ndarray, mean: np.ndarray, cov: np.ndarray) -> np.ndarray | None:
    det = float(np.linalg.det(cov))
    if not np.isfinite(det) or det <= 0:
        return None
    inv = np.linalg.inv(cov)
    diff = x - mean
    q = np.einsum("ij,jk,ik->i", diff, inv, diff)
    return -0.5 * (q + math.log(det) + 2.0 * math.log(2.0 * math.pi))


def _emissions(x, means, covs) -> np.ndarray | None:
    cols = []
    for m, c in zip(means, covs):
        lg = _log_gauss(x, m, c)
        if lg is None:
            return None
        cols.append(lg)
    return np.column_stack(cols)


def _forward(logb: np.ndarray, pi: np.ndarray, a: np.ndarray):
    t_len = logb.shape[0]
    mx = logb.max(axis=1, keepdims=True)
    b = np.exp(logb - mx)
    alpha = np.zeros((t_len, 2))
    c = np.zeros(t_len)
    v = pi * b[0]
    for t in range(t_len):
        if t > 0:
            v = (alpha[t - 1] @ a) * b[t]
        c[t] = v.sum()
        if not np.isfinite(c[t]) or c[t] <= 0:
            return None
        alpha[t] = v / c[t]
    ll = float(np.log(c).sum() + mx.sum())
    return alpha, b, c, ll


def _fit_hmm(x: np.ndarray):
    z = x[:, 1]
    low = z <= np.median(z)
    means, covs = [], []
    for mask in (low, ~low):
        if mask.sum() < 2:
            return None
        means.append(x[mask].mean(axis=0))
        covs.append(np.cov(x[mask].T, bias=True) + COV_EPS * np.eye(2))
    a = INIT_A.copy()
    pi = np.array([0.5, 0.5])
    prev_ll = -math.inf
    for _ in range(EM_ITERS):
        logb = _emissions(x, means, covs)
        if logb is None:
            return None
        fw = _forward(logb, pi, a)
        if fw is None:
            return None
        alpha, b, c, ll = fw
        if ll - prev_ll < EM_TOL:
            break
        prev_ll = ll
        t_len = x.shape[0]
        beta = np.ones((t_len, 2))
        for t in range(t_len - 2, -1, -1):
            beta[t] = a @ (b[t + 1] * beta[t + 1]) / c[t + 1]
        gamma = alpha * beta
        gamma = gamma / gamma.sum(axis=1, keepdims=True)
        xi = np.zeros((2, 2))
        for t in range(t_len - 1):
            xi += alpha[t][:, None] * a * (b[t + 1] * beta[t + 1])[None, :] / c[t + 1]
        occ = gamma.sum(axis=0)
        if occ.min() < 2.0:
            return None
        pi = gamma[0] / gamma[0].sum()
        a = xi / xi.sum(axis=1, keepdims=True)
        means, covs = [], []
        for k in range(2):
            g = gamma[:, k]
            m = (g[:, None] * x).sum(axis=0) / occ[k]
            diff = x - m
            covs.append((g[:, None] * diff).T @ diff / occ[k] + COV_EPS * np.eye(2))
            means.append(m)
        if not (np.all(np.isfinite(a)) and all(np.all(np.isfinite(cv)) for cv in covs)):
            return None
    return pi, a, means, covs


def _p_bull(x: np.ndarray) -> float | None:
    fit = _fit_hmm(x)
    if fit is None:
        return None
    pi, a, means, covs = fit
    bull = 0 if means[0][0] >= means[1][0] else 1
    sticky = (a + KAPPA * np.eye(2)) / (1.0 + KAPPA)
    logb = _emissions(x, means, covs)
    if logb is None:
        return None
    fw = _forward(logb, pi, sticky)
    if fw is None:
        return None
    p = fw[0][-1] @ sticky
    return float(p[bull])


def _features(spy_ret: np.ndarray, vix: np.ndarray, k: int) -> np.ndarray:
    v = vix[: k + 1]
    sd = float(v.std())
    z = (v - v.mean()) / sd if sd > 0 else np.zeros_like(v)
    return np.column_stack([spy_ret[1: k + 1], z[1: k + 1]])


def _regime_is_bull(spy_ret: np.ndarray, vix: np.ndarray, n_me: int) -> bool:
    bull = True  # regime at the first decision (month-end index WINDOW)
    for k in range(WINDOW + 1, n_me):
        p = _p_bull(_features(spy_ret, vix, k))
        if p is None:
            continue
        if bull and 1.0 - p >= DELTA:
            bull = False
        elif not bull and p >= DELTA:
            bull = True
    return bull


# ---------------------------------------------------------------- strategy
class Strategy(BaseStrategy):
    universe = SECTORS + SIGNALS
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        frame = prices[SECTORS + ["SPY"]].copy()
        frame["^VIX"] = prices["^VIX"].ffill().bfill()
        frame["^IRX"] = prices["^IRX"].ffill().fillna(0.0)
        me = frame.groupby(frame.index.to_period("M")).last()
        n_me = len(me)

        rets = me[SECTORS].pct_change().iloc[-WINDOW:]
        if n_me < WINDOW + 1 or rets.isna().to_numpy().any():
            valid = [t for t in SECTORS if pd.notna(prices[t].iloc[-1])]
            for t in valid:
                out[t] = 1.0 / len(valid)
            return out

        r = rets.to_numpy()
        irx = me["^IRX"].to_numpy(dtype=float)
        tau = irx[n_me - WINDOW - 1: n_me - 1] / 100.0 / 12.0
        tau_now = float(irx[-1]) / 100.0 / 12.0
        mu = r.mean(axis=0)
        s = _semicov(r, tau)

        spy_ret = me["SPY"].pct_change().to_numpy(dtype=float)
        vix = me["^VIX"].to_numpy(dtype=float)
        bull = _regime_is_bull(spy_ret, vix, n_me)

        held = np.array([max(float(ctx.holdings.get(t, 0.0)), 0.0) for t in SECTORS])
        clusters = _clusters(s)
        intra = np.zeros((len(SECTORS), len(clusters)))
        for c, idx in enumerate(clusters):
            hp = held[idx]
            wp = hp / hp.sum() if hp.sum() > 0 else np.full(len(idx), 1.0 / len(idx))
            sub_s = s[np.ix_(idx, idx)]
            intra[idx, c] = _solve(sub_s, mu[idx], tau_now, bull, wp, wp)

        cr = r @ intra
        cs = _semicov(cr, tau)
        cmu = cr.mean(axis=0)
        k = len(clusters)
        inter = _solve(cs, cmu, tau_now, bull, np.full(k, 1.0 / k), None)

        w = intra @ inter
        total = float(w.sum())
        if not np.isfinite(total) or total <= 0:
            w = np.full(len(SECTORS), 1.0 / len(SECTORS))
        else:
            w = w / total
        for t, v in zip(SECTORS, w):
            out[t] = float(v)
        return out
