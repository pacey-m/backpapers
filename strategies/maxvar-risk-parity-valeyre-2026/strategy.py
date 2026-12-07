"""Cross-asset risk parity with the Maximum Variance (MaxVar) correlation estimator.

Paper: Valeyre, S. (2026), "Cleaning correlation matrices with external
information: a review and the Maximum Variance estimator", arXiv:2611.30843.

Rules (meta.json "rules"):
1. Groups (K=3, disjoint): equities = SPY, QQQ, IWM, MDY, DIA, EFA, EEM, FEZ,
   EWJ, EWG, EWU, EWQ, EWI, EWP, EWN, EWH, EWY, EWT, EWS, EWA, EWC, INDA;
   bonds = SHY, IEI, IEF, TLH, TLT, EDV, BWX, IGOV; currencies = FXE, FXY, FXB,
   FXA, FXC, FXF, UUP. Vector e is 1 for equities and bonds and 0 for currencies.
2. Daily volatility: for each ETF, compute daily simple returns r_t. Run an EMA
   of squared returns over all available history:
   v_t^2 = (1 - 1/100) * v_{t-1}^2 + (1/100) * r_t^2. Initialise it with the
   mean squared return of the first 20 sessions.
3. Normalised returns: z_t = r_t / v_{t-1}.
4. Weekly returns: sum z_t over non-overlapping 5-session blocks counted
   backwards from the decision date. Use the most recent 130 complete blocks
   (650 sessions).
5. Empirical correlation: weighted average of the outer products of the weekly
   normalised-return vectors; block k weeks ago (k=0 most recent) gets weight
   (1 - 5/750)^k, weights normalised to sum to 1, no demeaning. Convert to a
   correlation matrix C via C_ij / sqrt(C_ii * C_jj).
6. MaxVar Step 1: for each group g, the leading eigenvector of C's sub-block
   on g, signed so its components sum positive, unit norm, zeros elsewhere,
   is column p_g of the n x 3 matrix P.
7. MaxVar Step 2: H = P' C P (G = I); H = Omega M Omega'; Z = P Omega.
8. MaxVar Step 3: delta = (n - sum(mu)) / (n - 3);
   F = Z M Z' + delta * (I_n - Z Z').
9. MaxVar Step 4: Fhat_ij = F_ij / sqrt(F_ii * F_jj).
10. Raw weights: w = Sigma^-1 Fhat^-1 e, Sigma = diag of current daily vols v_t,
    via a linear solve. Currency weights come out non-zero as hedges.
11. Scaling: with covariance Sigma Fhat Sigma, scale w to 10% ex-ante
    annualised volatility (daily vol * sqrt(252)). If gross exposure then
    exceeds 2, scale down proportionally to 2. Rest stays in cash.
12. Rebalance on the last session of each week; long and short allowed.

Implementation notes
* lookback = 700 sessions -> 699 daily returns. The volatility EMA is seeded
  with the mean squared return of the first 20 returns in the window, used as
  v^2 just before the first return, and then run over every return; so z_t is
  defined for every return and the last 650 of them form the 130 weekly blocks.
  If fewer than 650 normalised returns exist, all complete blocks are used.
* An ETF with any missing or non-positive price in the window (or a zero
  volatility) is dropped from that decision and gets weight 0; n, the groups
  and delta are recomputed (K = number of non-empty groups). With fewer than
  260 sessions of history, or if the linear algebra fails, all weights are 0.
* Every symmetric eigen-decomposition uses numpy.linalg.eigh. Columns of Omega
  are signed by their largest-magnitude entry (F does not depend on it).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITIES = ["SPY", "QQQ", "IWM", "MDY", "DIA", "EFA", "EEM", "FEZ", "EWJ", "EWG",
            "EWU", "EWQ", "EWI", "EWP", "EWN", "EWH", "EWY", "EWT", "EWS", "EWA",
            "EWC", "INDA"]
BONDS = ["SHY", "IEI", "IEF", "TLH", "TLT", "EDV", "BWX", "IGOV"]
CURRENCIES = ["FXE", "FXY", "FXB", "FXA", "FXC", "FXF", "UUP"]
GROUPS = [EQUITIES, BONDS, CURRENCIES]

VOL_ALPHA = 1.0 / 100.0
VOL_SEED_SESSIONS = 20
BLOCK = 5
N_BLOCKS = 130
BLOCK_DECAY = 1.0 - 5.0 / 750.0
TARGET_VOL = 0.10
MAX_GROSS = 2.0
MIN_HISTORY = 260


class Strategy(BaseStrategy):
    universe = EQUITIES + BONDS + CURRENCIES
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        zero = {t: 0.0 for t in self.universe}
        if len(prices) < MIN_HISTORY:
            return zero

        # Keep ETFs with a complete, positive price history in the window.
        px = prices[self.universe]
        ok = px.notna().all() & (px > 0).all()
        groups = [[t for t in g if bool(ok[t])] for g in GROUPS]
        tickers = [t for g in groups for t in g]
        if not tickers:
            return zero
        r = px[tickers].pct_change().iloc[1:].to_numpy(dtype=float)
        T, m = r.shape

        # Rule 2: EMA of squared returns, seeded with first 20 sessions.
        v2 = np.empty((T + 1, m))
        v2[0] = np.mean(r[:VOL_SEED_SESSIONS] ** 2, axis=0)
        for t in range(T):
            v2[t + 1] = (1.0 - VOL_ALPHA) * v2[t] + VOL_ALPHA * r[t] ** 2
        good = np.all(np.isfinite(v2) & (v2 > 0), axis=0)
        if not good.all():
            keep = set(t for t, g in zip(tickers, good) if g)
            groups = [[t for t in g if t in keep] for g in groups]
            idx = [i for i, g in enumerate(good) if g]
            tickers = [tickers[i] for i in idx]
            r, v2 = r[:, idx], v2[:, idx]
            m = len(tickers)
            if m == 0:
                return zero

        # Rule 3: normalised returns.
        z = r / np.sqrt(v2[:-1])
        vol_now = np.sqrt(v2[-1])

        # Rule 4-5: weekly blocks counted back from t, exponentially weighted.
        n_blocks = min(N_BLOCKS, T // BLOCK)
        if n_blocks < 2:
            return zero
        cov = np.zeros((m, m))
        wsum = 0.0
        for k in range(n_blocks):
            x = z[T - BLOCK * (k + 1): T - BLOCK * k].sum(axis=0)
            wk = BLOCK_DECAY ** k
            cov += wk * np.outer(x, x)
            wsum += wk
        cov /= wsum
        d = np.sqrt(np.diag(cov))
        if np.any(d <= 0) or not np.all(np.isfinite(d)):
            return zero
        C = cov / np.outer(d, d)

        # Rule 6: group leading eigenvectors.
        groups = [g for g in groups if g]
        K = len(groups)
        pos = {t: i for i, t in enumerate(tickers)}
        P = np.zeros((m, K))
        for j, g in enumerate(groups):
            ix = [pos[t] for t in g]
            _, vecs = np.linalg.eigh(C[np.ix_(ix, ix)])
            p = vecs[:, -1]
            if p.sum() < 0:
                p = -p
            P[ix, j] = p / np.linalg.norm(p)

        # Rule 7: H = P'CP, eigen-decomposition, Z = P Omega.
        H = P.T @ C @ P
        H = 0.5 * (H + H.T)
        mu, omega = np.linalg.eigh(H)
        for j in range(K):
            if omega[np.argmax(np.abs(omega[:, j])), j] < 0:
                omega[:, j] = -omega[:, j]
        Z = P @ omega

        # Rule 8-9: flatten the residual spectrum and renormalise.
        delta = (m - float(mu.sum())) / (m - K) if m > K else 0.0
        F = Z @ np.diag(mu) @ Z.T + delta * (np.eye(m) - Z @ Z.T)
        fd = np.sqrt(np.diag(F))
        if np.any(~np.isfinite(fd)) or np.any(fd <= 0):
            return zero
        Fhat = F / np.outer(fd, fd)

        # Rule 10: w = Sigma^-1 Fhat^-1 e.
        e = np.array([0.0 if t in CURRENCIES else 1.0 for t in tickers])
        try:
            w = np.linalg.solve(Fhat, e) / vol_now
        except np.linalg.LinAlgError:
            return zero

        # Rule 11: 10% ex-ante annualised vol, gross capped at 2.
        sigma = np.outer(vol_now, vol_now) * Fhat
        port_var = float(w @ sigma @ w) * 252.0
        if not math.isfinite(port_var) or port_var <= 0:
            return zero
        w = w * (TARGET_VOL / math.sqrt(port_var))
        gross = float(np.abs(w).sum())
        if gross > MAX_GROSS:
            w = w * (MAX_GROSS / gross)
        if not np.all(np.isfinite(w)):
            return zero

        out = dict(zero)
        for t, wt in zip(tickers, w):
            out[t] = float(wt)
        return out
