"""Variance-kurtosis minimising portfolio with Higher-Order Average Oracle (HOAO) filtering.

Paper: Ruelloux, P., Bongiorno, C. and Challet, D. (2026), "Nonlinear Shrinkage
for Higher Moments Estimation in Large Portfolios", arXiv:2611.27274.

Rules (meta.json "rules"):
1. Universe selection: on each month-end decision date take the current S&P 500
   members with complete adjusted closes over the last 101 sessions (100 daily
   returns) and positive return variance. For each ticker compute a fixed integer
   hash: h = 0; for each character c, h = (h*131 + ord(c)) mod 2147483647. Keep
   the 50 members with the smallest h (ties broken alphabetically). These are the
   n=50 portfolio stocks.
2. In-sample (IS) window: the last 100 daily simple returns ending on the decision
   date. Compute each stock's IS mean and standard deviation (1/T normalisation).
   Standardise: z = (x - mean)/sd, giving a 100x50 matrix Z.
3. Calibration pairs: draw 200 pairs with numpy RandomState seeded by the decision
   date as an integer YYYYMMDD. For each pair, draw an anchor session tau uniformly
   among the sessions in the available history. The anchor must leave 100 training
   returns ending at tau and 100 test returns from tau+2 to tau+101, and the test
   window must end on or before the decision date. Draw 50 stocks uniformly without
   replacement among the current members with complete prices over both windows.
   Standardise the training and test windows separately.
4. Correlation oracle per pair: eigenvectors of the training correlation
   (Z_tr' Z_tr / 100), sorted by descending eigenvalue; rotate the standardised test
   returns into this basis; record the test variance (mean of squares after
   re-centring) of each rotated coordinate by rank. Average over pairs -> lambda_bar.
5. Cokurtosis oracle per pair: U_tr = eigenvectors (descending) of
   G = Z_tr' [(Z_tr Z_tr')^3 elementwise] Z_tr / T^2. y_t = U_tr' z_t on the test
   window; B_ij = mean over test days of y_it^2 y_jt^2. Average over pairs -> B_bar.
6. Current estimates: (a) C0 = V diag(lambda_bar) V' with V the eigenvectors of the
   IS sample correlation (descending); C = diag(C0)^-1/2 C0 diag(C0)^-1/2;
   Sigma = D C D, D = diag(IS sds). (b) U = eigenvectors of G on the current Z
   (descending); v = U' D w; m4(w) = 3 (v∘v)' B_bar (v∘v) - 2 sum_i B_bar_ii v_i^4.
7. Optimisation: minimise sigma2(w)/s^2 + gamma m4(w)/s^4 s.t. sum(w) = 1,
   gamma = 1, s^2 = IS variance of the equal-weight portfolio of the 50 stocks.
   Short sales allowed. Start from the closed-form minimum-variance solution, then
   iterate Newton steps on the budget hyperplane until max projected-gradient
   component < 1e-8 or 200 iterations.
8. Scaling: if sum(|w|) > 2, multiply all weights by 2/sum(|w|) (rest in cash);
   otherwise use w as is. Non-selected members get 0. Hold until next month-end.

Implementation notes
* np.random is not allowed by the engine's validator, so the MT19937 generator of
  numpy's legacy RandomState is re-implemented here in pure Python (integer
  seeding via init_genrand, randint by masked rejection, choice without
  replacement = first 50 entries of a Fisher-Yates permutation using
  random_interval). It is created fresh on every call, so the draws depend only
  on the decision date. Per pair: tau = randint(lo, hi + 1), then
  choice(eligible, 50, replace=False) over the eligible tickers sorted
  alphabetically.
* The "available history" is the lookback window (500 sessions), giving about 299
  valid anchors. Number of pair attempts = min(200, number of valid anchors). An
  anchor with fewer than 50 eligible stocks yields no pair (no stock draw).
  Eligible means finite returns over both windows and positive variance in each
  (needed to standardise). Fewer than 50 valid pairs, fewer than 50 selected
  stocks or any non-finite result -> equal weight over the selected stocks.
* Returns are simple returns of adjusted closes; return k runs from row k to k+1.
  Anchor session tau (a price row) has training returns ending at tau and test
  returns ending at sessions tau+2 ... tau+101.
* Newton steps solve the KKT system on the budget hyperplane, with backtracking on
  the objective (and a projected-gradient direction if the Newton direction is not
  a descent direction); the stopping rule is the one in rule 7.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_STOCKS = 50
WINDOW = 100
N_PAIRS = 200
MIN_PAIRS = 50
GAMMA = 1.0
MAX_GROSS = 2.0
TOL = 1e-8
MAX_ITER = 200
HASH_MOD = 2147483647


class _MT19937:
    """Pure-Python copy of numpy legacy RandomState's Mersenne Twister draws."""

    def __init__(self, seed: int) -> None:
        mt = [0] * 624
        mt[0] = seed & 0xFFFFFFFF
        for i in range(1, 624):
            mt[i] = (1812433253 * (mt[i - 1] ^ (mt[i - 1] >> 30)) + i) & 0xFFFFFFFF
        self.mt = mt
        self.pos = 624

    def _twist(self) -> None:
        mt = self.mt
        for i in range(624):
            y = (mt[i] & 0x80000000) | (mt[(i + 1) % 624] & 0x7FFFFFFF)
            v = mt[(i + 397) % 624] ^ (y >> 1)
            if y & 1:
                v ^= 0x9908B0DF
            mt[i] = v
        self.pos = 0

    def next32(self) -> int:
        if self.pos >= 624:
            self._twist()
        y = self.mt[self.pos]
        self.pos += 1
        y ^= y >> 11
        y ^= (y << 7) & 0x9D2C5680
        y ^= (y << 15) & 0xEFC60000
        y ^= y >> 18
        return y & 0xFFFFFFFF

    @staticmethod
    def _mask(rng: int) -> int:
        m = rng
        for s in (1, 2, 4, 8, 16):
            m |= m >> s
        return m

    def interval(self, mx: int) -> int:
        if mx == 0:
            return 0
        mask = self._mask(mx)
        while True:
            val = self.next32() & mask
            if val <= mx:
                return val

    def randint(self, low: int, high: int) -> int:
        """Uniform integer in [low, high)."""
        return low + self.interval(high - 1 - low)

    def permutation(self, n: int) -> list[int]:
        arr = list(range(n))
        for i in range(n - 1, 0, -1):
            j = self.interval(i)
            arr[i], arr[j] = arr[j], arr[i]
        return arr


def _hash(ticker: str) -> int:
    h = 0
    for c in ticker:
        h = (h * 131 + ord(c)) % HASH_MOD
    return h


def _standardise(x: np.ndarray) -> np.ndarray:
    return (x - x.mean(axis=0)) / x.std(axis=0)


def _eig_desc(m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    vals, vecs = np.linalg.eigh(m)
    return vals[::-1], vecs[:, ::-1]


def _g_matrix(z: np.ndarray) -> np.ndarray:
    t = z.shape[0]
    return z.T @ ((z @ z.T) ** 3) @ z / t ** 2


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cols = sorted(prices.columns)
        px = prices[cols].to_numpy(dtype=float)
        n_rows = px.shape[0]
        if n_rows < WINDOW + 1:
            return {}
        rets = px[1:] / px[:-1] - 1.0

        # Rule 1: universe selection by fixed hash.
        is_all = rets[-WINDOW:]
        sd_all = is_all.std(axis=0)
        ok = np.isfinite(is_all).all(axis=0) & np.isfinite(sd_all) & (sd_all > 0)
        elig = [cols[i] for i in range(len(cols)) if ok[i]]
        elig.sort(key=lambda t: (_hash(t), t))
        chosen = elig[:N_STOCKS]
        if not chosen:
            return {}
        equal = {t: 1.0 / len(chosen) for t in chosen}
        if len(chosen) < N_STOCKS:
            return equal
        sel = np.array([cols.index(t) for t in chosen])

        # Rule 3-5: calibration pairs (Average Oracle).
        lo, hi = WINDOW, n_rows - WINDOW - 2
        n_anchors = hi - lo + 1
        if n_anchors <= 0:
            return equal
        seed = ctx.date.year * 10000 + ctx.date.month * 100 + ctx.date.day
        gen = _MT19937(seed)
        lam_sum = np.zeros(N_STOCKS)
        b_sum = np.zeros((N_STOCKS, N_STOCKS))
        count = 0
        for _ in range(min(N_PAIRS, n_anchors)):
            tau = gen.randint(lo, hi + 1)
            tr = rets[tau - WINDOW:tau]
            te = rets[tau + 1:tau + 1 + WINDOW]
            sd_tr, sd_te = tr.std(axis=0), te.std(axis=0)
            good = (np.isfinite(tr).all(axis=0) & np.isfinite(te).all(axis=0)
                    & np.isfinite(sd_tr) & np.isfinite(sd_te) & (sd_tr > 0) & (sd_te > 0))
            cand = np.flatnonzero(good)
            if len(cand) < N_STOCKS:
                continue
            perm = gen.permutation(len(cand))[:N_STOCKS]
            idx = cand[np.array(perm)]
            z_tr = _standardise(tr[:, idx])
            z_te = _standardise(te[:, idx])
            _, v_tr = _eig_desc(z_tr.T @ z_tr / WINDOW)
            rot = z_te @ v_tr
            rot = rot - rot.mean(axis=0)
            lam_sum += (rot ** 2).mean(axis=0)
            _, u_tr = _eig_desc(_g_matrix(z_tr))
            y2 = (z_te @ u_tr) ** 2
            b_sum += y2.T @ y2 / WINDOW
            count += 1
        if count < MIN_PAIRS:
            return equal
        lam_bar = lam_sum / count
        b_bar = b_sum / count
        b_diag = np.diag(b_bar)

        # Rule 2 and 6: current filtered estimates.
        x = rets[-WINDOW:, sel]
        sd = x.std(axis=0)
        z = (x - x.mean(axis=0)) / sd
        _, v = _eig_desc(z.T @ z / WINDOW)
        c0 = v @ np.diag(lam_bar) @ v.T
        d0 = np.sqrt(np.diag(c0))
        sigma = (c0 / np.outer(d0, d0)) * np.outer(sd, sd)
        _, u = _eig_desc(_g_matrix(z))
        a = u.T * sd[None, :]  # v = U' D w
        s2 = float(x.mean(axis=1).var())
        if not np.isfinite(s2) or s2 <= 0 or not np.isfinite(sigma).all():
            return equal
        s4 = s2 * s2

        def objective(w: np.ndarray) -> float:
            vv = a @ w
            q = vv * vv
            m4 = 3.0 * q @ b_bar @ q - 2.0 * float((b_diag * q * q).sum())
            return float(w @ sigma @ w / s2 + GAMMA * m4 / s4)

        def gradient(w: np.ndarray) -> np.ndarray:
            vv = a @ w
            gv = 12.0 * vv * (b_bar @ (vv * vv)) - 8.0 * b_diag * vv ** 3
            return 2.0 * sigma @ w / s2 + GAMMA * (a.T @ gv) / s4

        def hessian(w: np.ndarray) -> np.ndarray:
            vv = a @ w
            hv = (12.0 * np.diag(b_bar @ (vv * vv)) + 24.0 * np.outer(vv, vv) * b_bar
                  - 24.0 * np.diag(b_diag * vv * vv))
            return 2.0 * sigma / s2 + GAMMA * (a.T @ hv @ a) / s4

        # Rule 7: minimum-variance start, then Newton steps on sum(w) = 1.
        n = N_STOCKS
        ones = np.ones(n)
        try:
            inv1 = np.linalg.solve(sigma, ones)
        except np.linalg.LinAlgError:
            return equal
        w = inv1 / inv1.sum()
        if not np.isfinite(w).all():
            return equal
        for _ in range(MAX_ITER):
            g = gradient(w)
            pg = g - g.mean()
            if np.max(np.abs(pg)) < TOL:
                break
            kkt = np.zeros((n + 1, n + 1))
            kkt[:n, :n] = hessian(w)
            kkt[:n, n] = 1.0
            kkt[n, :n] = 1.0
            try:
                dw = np.linalg.solve(kkt, np.concatenate([-g, [0.0]]))[:n]
            except np.linalg.LinAlgError:
                dw = -pg
            if not np.isfinite(dw).all() or float(g @ dw) >= 0:
                dw = -pg
            f0 = objective(w)
            step, moved = 1.0, False
            while step > 1e-12:
                w_new = w + step * dw
                if objective(w_new) < f0:
                    moved = True
                    break
                step *= 0.5
            if not moved:
                break
            w = w_new
        if not np.isfinite(w).all():
            return equal

        # Rule 8: gross exposure cap.
        gross = float(np.abs(w).sum())
        if gross > MAX_GROSS:
            w = w * (MAX_GROSS / gross)
        return {t: float(wi) for t, wi in zip(chosen, w)}
