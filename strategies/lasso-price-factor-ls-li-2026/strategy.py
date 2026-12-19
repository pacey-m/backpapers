"""LASSO-selected price factors, long-short decile ranking.

Paper: Li, S. (2026), "LASSO Regression on Asset Pricing Factor Selection",
Advances in Economics Management and Political Sciences.
doi:10.54254/2754-1169/2026.ab38913

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (month-end, last session of
   the month).
2. Factors, computed per stock from adjusted daily closes at a given month-end t:
   mom_1m (return over the last 21 sessions), mom_3m (63 sessions), mom_6m
   (126 sessions), mom_6m_skip1 (return from 126 to 21 sessions ago), vol_3m
   (std of daily returns over 63 sessions), vol_6m (126 sessions), max_ret (max
   daily return over 21 sessions), min_ret (min daily return over 21 sessions),
   skew_3m (skewness of daily returns over 63 sessions), dist_high (close
   divided by max close over 126 sessions, minus 1), ma_gap (close divided by
   its 50-session mean, minus 1), beta_6m (beta of daily returns against the
   equal-weighted average return of the current members over 126 sessions).
3. At each date, winsorize each factor cross-sectionally at the 1st and 99th
   percentiles, then z-score it across stocks. Replace missing values with 0.
4. Training set: the previous 12 month-ends before t (t-12 to t-1, spaced 21
   sessions apart). For each, the factors are known at that month-end and the
   target is the stock's return over the following 21 sessions, demeaned
   across stocks. Only stocks with complete data are used.
5. Fit a LASSO (L1-penalised least squares, no intercept after demeaning) on
   the pooled training rows by coordinate descent. Choose the penalty alpha by
   4-fold blocked cross-validation by month, over the grid alpha in
   {1e-4, 3e-4, 1e-3, 3e-3, 1e-2} (target in decimal returns, z-scored
   features). Refit on all training rows with the chosen alpha.
6. Predict each current stock's next-month return as the dot product of the
   fitted coefficients and its z-scored factors at t.
7. If all coefficients are zero, hold no position (all weights 0).
8. Otherwise rank stocks by predicted return. Go long the top 10% in equal
   weight, summing to +0.5, and short the bottom 10% in equal weight, summing
   to -0.5. Gross exposure is 1.0, net exposure is about 0, no cash needed.
9. Rebalance monthly at the month-end close, with execution at the next
   session per the engine.

Implementation notes
* Month-end t is the last row of ``prices``; the training month-ends are the
  rows 21, 42, ..., 252 sessions earlier (the "spaced 21 sessions apart"
  reading). The forced first decision is not a month-end; it is treated the
  same way.
* A stock has "complete data" at a date when its closes over the 127 sessions
  ending there (126 daily returns) are all present; only such stocks get
  factors, enter the cross-sectional winsorize/z-score, the training set and
  the ranking. Training rows also need the 21-session forward close. Factor
  values that are still undefined (e.g. skewness of a flat series) are set to
  0 after z-scoring.
* The beta market proxy is the cross-sectional mean daily return of all
  columns of ``prices`` (today's members) priced on each day.
* Winsorize uses linear-interpolated percentiles; z-scores use the population
  standard deviation (a factor with zero spread becomes 0).
* LASSO objective: (1/(2n))*||y - Xb||^2 + alpha*||b||_1, solved by
  coordinate descent with soft thresholding, a fixed 200 sweeps from b = 0.
  CV folds are 4 consecutive blocks of 3 training months; the alpha with the
  lowest mean held-out MSE wins (ties go to the smaller alpha).
* Decile size is floor(10% of ranked stocks), at least 1. Ties in the
  prediction are broken by ticker. Fewer than 50 stocks with complete data at
  t, or too little history, gives no position.
* lookback = 400 sessions: 252 sessions of training dates + 127 for factors.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STEP = 21                 # sessions between month-ends, forward-return horizon
N_TRAIN = 12              # training month-ends
HIST = 126                # daily returns needed for the longest factor
ALPHAS = [1e-4, 3e-4, 1e-3, 3e-3, 1e-2]
N_FOLDS = 4
N_ITER = 200
WINSOR = (0.01, 0.99)
DECILE = 0.10
SIDE_WEIGHT = 0.5
MIN_STOCKS = 50
REQUIRED_ROWS = STEP * N_TRAIN + HIST + 1


def _factors(p: np.ndarray, r: np.ndarray, m: np.ndarray, i: int) -> tuple[np.ndarray, np.ndarray]:
    """Raw factor matrix (stocks x 12) at row i and the complete-data mask."""
    ok = np.isfinite(p[i - HIST:i + 1]).all(axis=0) & (p[i - HIST:i + 1] > 0).all(axis=0)
    with np.errstate(all="ignore"):
        close = p[i]
        r21 = r[i - 20:i + 1]
        r63 = r[i - 62:i + 1]
        r126 = r[i - 125:i + 1]
        mu63 = r63.mean(axis=0)
        sd63 = r63.std(axis=0)
        skew = ((r63 - mu63) ** 3).mean(axis=0) / sd63 ** 3
        mw = m[i - 125:i + 1]
        mdev = mw - mw.mean()
        mvar = float((mdev ** 2).mean())
        cov = ((r126 - r126.mean(axis=0)) * mdev[:, None]).mean(axis=0)
        beta = cov / mvar if mvar > 0 else np.full(p.shape[1], np.nan)
        F = np.column_stack([
            close / p[i - 21] - 1.0,
            close / p[i - 63] - 1.0,
            close / p[i - 126] - 1.0,
            p[i - 21] / p[i - 126] - 1.0,
            sd63,
            r126.std(axis=0),
            r21.max(axis=0),
            r21.min(axis=0),
            skew,
            close / p[i - 125:i + 1].max(axis=0) - 1.0,
            close / p[i - 49:i + 1].mean(axis=0) - 1.0,
            beta,
        ])
    return F, ok


def _standardize(X: np.ndarray) -> np.ndarray:
    """Winsorize at 1/99 percentiles, z-score per column, NaN -> 0."""
    Z = np.zeros_like(X)
    for j in range(X.shape[1]):
        col = X[:, j]
        fin = np.isfinite(col)
        if fin.sum() < 2:
            continue
        lo, hi = np.quantile(col[fin], WINSOR)
        c = np.clip(col, lo, hi)
        mu = float(c[fin].mean())
        sd = float(c[fin].std())
        if sd > 0:
            z = (c - mu) / sd
            Z[:, j] = np.where(np.isfinite(z), z, 0.0)
    return Z


def _lasso(X: np.ndarray, y: np.ndarray, alpha: float) -> np.ndarray:
    """Coordinate descent on (1/(2n))||y - Xb||^2 + alpha ||b||_1."""
    n = len(y)
    G = X.T @ X / n
    c = X.T @ y / n
    b = np.zeros(X.shape[1])
    for _ in range(N_ITER):
        for j in range(len(b)):
            gjj = G[j, j]
            if gjj <= 0:
                b[j] = 0.0
                continue
            rho = c[j] - float(G[j] @ b) + gjj * b[j]
            b[j] = np.sign(rho) * max(abs(rho) - alpha, 0.0) / gjj
    return b


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < REQUIRED_ROWS:
            return {}
        p = prices.to_numpy(dtype=float)
        tickers = np.array([str(c) for c in prices.columns])
        r = np.full_like(p, np.nan)
        with np.errstate(all="ignore"):
            r[1:] = p[1:] / p[:-1] - 1.0
        fin = np.isfinite(r)
        cnt = fin.sum(axis=1)
        with np.errstate(all="ignore"):
            m = np.where(cnt > 0, np.where(fin, r, 0.0).sum(axis=1) / cnt, np.nan)

        last = len(p) - 1
        F_t, ok_t = _factors(p, r, m, last)
        if ok_t.sum() < MIN_STOCKS:
            return {}
        Z_t = _standardize(F_t[ok_t])

        # Training rows, oldest month first.
        Xs, ys, months = [], [], []
        for k in range(N_TRAIN, 0, -1):
            i = last - STEP * k
            F, ok = _factors(p, r, m, i)
            if ok.sum() < 2:
                continue
            Z = _standardize(F[ok])
            with np.errstate(all="ignore"):
                target = p[i + STEP][ok] / p[i][ok] - 1.0
            keep = np.isfinite(target)
            if keep.sum() < 2:
                continue
            y = target[keep] - target[keep].mean()
            Xs.append(Z[keep])
            ys.append(y)
            months.append(np.full(len(y), N_TRAIN - k))
        if len(Xs) < N_FOLDS:
            return {}
        X = np.vstack(Xs)
        y = np.concatenate(ys)
        month = np.concatenate(months)

        # 4-fold blocked CV by month.
        uniq = np.unique(month)
        folds = np.array_split(uniq, N_FOLDS)
        best_alpha, best_mse = ALPHAS[0], np.inf
        for alpha in ALPHAS:
            errs = []
            for fold in folds:
                test = np.isin(month, fold)
                b = _lasso(X[~test], y[~test], alpha)
                errs.append(float(np.mean((y[test] - X[test] @ b) ** 2)))
            mse = float(np.mean(errs))
            if mse < best_mse:
                best_alpha, best_mse = alpha, mse
        coef = _lasso(X, y, best_alpha)
        if np.all(coef == 0.0):
            return {}

        pred = Z_t @ coef
        names = tickers[ok_t]
        order = np.lexsort((names, pred))  # ascending prediction, ties by ticker
        k = max(1, int(len(order) * DECILE))
        shorts = names[order[:k]]
        longs = names[order[-k:]]
        w = SIDE_WEIGHT / k
        out: dict[str, float] = {}
        for t in shorts:
            out[str(t)] = -float(w)
        for t in longs:
            out[str(t)] = float(w)
        return out
