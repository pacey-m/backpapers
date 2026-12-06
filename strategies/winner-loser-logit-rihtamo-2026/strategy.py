"""Winner/Loser classification with a smoothed multinomial logit on return anomalies.

Paper: Rihtamo, R., Lof, M. and Nyberg, H. (2026), "Predicting Winner and Loser
Stocks: A Classification Approach to Return-Based Anomalies", Journal of
Forecasting. doi:10.1002/for.70247

Rules (meta.json "rules"):
1. Universe: on each month-end decision date, the S&P 500 members of that date.
   Drop a stock if it lacks a valid adjusted close on any session needed for its
   features at that date.
2. Month-ends are the last session of each calendar month in the price window.
   Daily returns are simple returns of adjusted closes.
3. Features at a month-end date s, for each stock: (1) STR = return over the last
   21 sessions; (2) MOM = return from session s-252 to session s-21; (3) VOL =
   standard deviation of daily returns over the last 21 sessions; (4) MAX =
   largest daily return over the last 21 sessions.
4. Standardise each feature cross-sectionally at each date: winsorise at the 1st
   and 99th percentiles, subtract the cross-sectional mean, divide by the
   cross-sectional standard deviation, then clip to [-3, 3].
5. Training sets: for each of the last 9 completed months k = 1..9, the target
   month runs from month-end m(k-1) back to month-end m(k), where m(0) is the
   current decision date. Features are taken at m(k). The label is each stock's
   return from m(k) to m(k-1): 'winner' if it is in the top 10% of that month's
   cross-section, 'loser' if it is in the bottom 10%, 'middle' otherwise. Use
   only stocks that were S&P 500 members at m(k) and have prices at both dates.
6. For each training month, fit a multinomial logit with 'middle' as the base
   class. Each of the winner and loser equations has an intercept and the 4
   feature coefficients. Fit by Newton-Raphson (at most 25 iterations, stop when
   the coefficient change is below 1e-6) with a small L2 penalty of 1e-3 on the
   non-intercept coefficients.
7. Smoothing: average the coefficient vectors of the 9 monthly fits with equal
   weight. If fewer than 6 monthly fits are available, hold no positions.
8. Prediction: apply the averaged coefficients to the current month-end's
   standardised features. For each current member, compute P(winner) and
   P(loser) and the score = P(winner) - P(loser).
9. Portfolio: rank stocks by score. Go long the top 10% (rounded down, at least
   1 stock) with equal weights summing to +1.0. Go short the bottom 10% with
   equal weights summing to -1.0. Gross exposure is 2.0 and net exposure is 0.
10. Rebalance at every month-end. Weights are held until the next month-end. No
    other capital is invested.

Implementation notes
* Membership at past month-ends: the engine only passes the decision date's
  members, so the training sets use today's members that have the needed prices
  at m(k) and m(k-1) (stocks that left the index since m(k) are missing).
* Sessions "needed for features" at s: closes at s-252 and s-21..s (all must be
  finite and positive). VOL uses the sample standard deviation (ddof=1); the
  cross-sectional standard deviation also uses ddof=1. Percentiles use linear
  interpolation. A zero cross-sectional std gives a standardised value of 0.
* Labels: winner if the month's return >= its 90th percentile, loser if <= its
  10th percentile (percentiles of that month's training cross-section).
* The logit maximises sum(log-likelihood) - 0.5 * 1e-3 * ||slopes||^2. Newton
  steps stop after 25 iterations or when the largest absolute coefficient change
  is below 1e-6. A fit that is singular or non-finite, or a month with fewer
  than 10 usable stocks or an empty winner/loser class, is skipped. Months whose
  features lack 252 sessions of history in the window are also skipped.
* The engine's forced first decision is not a month-end; there the decision
  date stands in for m(0) and the previous calendar month-ends are m(1)..m(9).
* Ranking ties are broken by ticker (alphabetical). If there are too few stocks
  for disjoint long and short legs, no positions are held.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STR_WINDOW = 21
MOM_WINDOW = 252
TRAIN_MONTHS = 9
MIN_FITS = 6
DECILE = 0.10
WINSOR = (0.01, 0.99)
CLIP = 3.0
L2 = 1e-3
MAX_ITER = 25
TOL = 1e-6
MIN_TRAIN_STOCKS = 10


def _features(a: np.ndarray, i: int) -> tuple[np.ndarray, np.ndarray]:
    """Raw features (n_cols x 4) at row i and a validity mask over columns."""
    n_cols = a.shape[1]
    if i - MOM_WINDOW < 0:
        return np.zeros((n_cols, 4)), np.zeros(n_cols, dtype=bool)
    window = a[i - STR_WINDOW : i + 1]
    c252 = a[i - MOM_WINDOW]
    valid = np.all(np.isfinite(window) & (window > 0), axis=0) & np.isfinite(c252) & (c252 > 0)
    safe_w = np.where(np.isfinite(window) & (window > 0), window, 1.0)
    safe_252 = np.where(np.isfinite(c252) & (c252 > 0), c252, 1.0)
    rets = safe_w[1:] / safe_w[:-1] - 1.0
    str_ = safe_w[-1] / safe_w[0] - 1.0
    mom = safe_w[0] / safe_252 - 1.0
    vol = rets.std(axis=0, ddof=1)
    mx = rets.max(axis=0)
    return np.column_stack([str_, mom, vol, mx]), valid


def _standardise(x: np.ndarray) -> np.ndarray:
    out = np.zeros(x.shape, dtype=float)
    for j in range(x.shape[1]):
        col = x[:, j]
        lo, hi = np.quantile(col, WINSOR)
        w = np.clip(col, lo, hi)
        sd = w.std(ddof=1) if len(w) > 1 else 0.0
        if not np.isfinite(sd) or sd <= 0.0:
            continue
        out[:, j] = np.clip((w - w.mean()) / sd, -CLIP, CLIP)
    return out


def _probs(x: np.ndarray, b: np.ndarray) -> np.ndarray:
    """P(winner), P(loser) (n x 2) with 'middle' as the base class."""
    eta = x @ b
    m = np.maximum(eta.max(axis=1), 0.0)
    e = np.exp(eta - m[:, None])
    denom = np.exp(-m) + e.sum(axis=1)
    return e / denom[:, None]


def _fit(x: np.ndarray, y: np.ndarray) -> np.ndarray | None:
    n, p = x.shape
    b = np.zeros((p, 2))
    pen = np.diag(np.r_[0.0, np.full(p - 1, L2)])
    for _ in range(MAX_ITER):
        pr = _probs(x, b)
        g = x.T @ (y - pr) - pen @ b
        grad = np.r_[g[:, 0], g[:, 1]]
        info = np.zeros((2 * p, 2 * p))
        for j in range(2):
            for k in range(2):
                w = pr[:, j] * ((1.0 if j == k else 0.0) - pr[:, k])
                block = x.T @ (x * w[:, None])
                if j == k:
                    block = block + pen
                info[j * p : (j + 1) * p, k * p : (k + 1) * p] = block
        try:
            step = np.linalg.solve(info, grad)
        except np.linalg.LinAlgError:
            return None
        if not np.all(np.isfinite(step)):
            return None
        b = b + np.column_stack([step[:p], step[p:]])
        if float(np.max(np.abs(step))) < TOL:
            break
    return b if np.all(np.isfinite(b)) else None


def _design(z: np.ndarray) -> np.ndarray:
    return np.column_stack([np.ones(len(z)), z])


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 470

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        a = np.array(prices.to_numpy(dtype=float), dtype=float, copy=True)
        tickers = np.array([str(c) for c in prices.columns], dtype=object)
        rows = pd.Series(np.arange(len(prices)), index=prices.index)
        month_ends = np.array(
            rows.groupby(prices.index.to_period("M")).last().to_numpy(), dtype=int, copy=True
        )
        month_ends[-1] = len(prices) - 1  # m(0) is the decision date

        fits = []
        for k in range(1, TRAIN_MONTHS + 1):
            if len(month_ends) - 1 - k < 0:
                break
            i_k, i_next = int(month_ends[-1 - k]), int(month_ends[-k])
            raw, valid = _features(a, i_k)
            p0, p1 = a[i_k], a[i_next]
            ok = valid & np.isfinite(p1) & (p1 > 0)
            if ok.sum() < MIN_TRAIN_STOCKS:
                continue
            ret = p1[ok] / p0[ok] - 1.0
            hi, lo = np.quantile(ret, [1.0 - DECILE, DECILE])
            y = np.column_stack([(ret >= hi), (ret <= lo)]).astype(float)
            if y[:, 0].sum() == 0 or y[:, 1].sum() == 0:
                continue
            b = _fit(_design(_standardise(raw[ok])), y)
            if b is not None:
                fits.append(b)

        if len(fits) < MIN_FITS:
            return {}
        b_bar = np.mean(np.stack(fits), axis=0)

        raw, valid = _features(a, len(prices) - 1)
        n_valid = int(valid.sum())
        n_leg = max(1, int(math.floor(DECILE * n_valid)))
        if n_valid < 2 * n_leg:
            return {}
        pr = _probs(_design(_standardise(raw[valid])), b_bar)
        ranked = pd.DataFrame(
            {"ticker": tickers[valid].astype(str), "score": pr[:, 0] - pr[:, 1]}
        )
        longs = list(
            ranked.sort_values(["score", "ticker"], ascending=[False, True])["ticker"].iloc[:n_leg]
        )
        shorts = list(
            ranked.sort_values(["score", "ticker"], ascending=[True, True])["ticker"].iloc[:n_leg]
        )

        out = {t: 1.0 / n_leg for t in longs}
        out.update({t: -1.0 / n_leg for t in shorts})
        return {t: float(w) for t, w in out.items()}
