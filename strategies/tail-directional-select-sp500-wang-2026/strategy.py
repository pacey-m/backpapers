"""Directional tail-based stock selection with calibrated forecast intervals.

Paper: Wang, Y. (2026), "Beyond Point Forecasts: Tail Information and Equity
Portfolio Formation", SSRN Working Paper. doi:10.2139/ssrn.7685651

Rules (meta.json "rules"):
1. Universe: on each month-end decision date (last session of the month), the
   stocks that are S&P 500 members that day. Use only stocks with complete
   daily closes over the lookback needed below.
2. Feature dates are month-ends, taken as the last session of each calendar
   month in the price history.
3. At any feature date s and for each stock, compute three raw features from
   daily adjusted closes: (a) R1 = return over the last 21 sessions; (b) MOM =
   return from 252 sessions before s to 21 sessions before s; (c) VOL =
   standard deviation of daily simple returns over the last 63 sessions.
4. At each feature date, convert each feature to a cross-sectional percentile
   rank across the stocks available that date, centred to the range [-0.5, 0.5].
5. Training sample: the 12 most recent month-end feature dates s strictly
   before the decision date t whose next-month return is fully known at t. The
   target is the return from month-end s to the next month-end, minus that
   month's cross-sectional mean return. Pool all stock-month observations and
   fit OLS with an intercept on the three ranked features. If fewer than 12
   such months exist, use those available, with a minimum of 6.
6. Calibration of errors: for every training observation, compute the residual
   (realised demeaned return minus fitted value). Divide it by the stock's
   monthly volatility at s, sigma = VOL * sqrt(21). Pool these standardised
   errors.
7. For each coverage level c in {50%, 80%, 90%}, take the pooled
   standardised-error quantiles at (1-c)/2 (lower) and (1+c)/2 (upper).
8. At decision date t, compute each current member's point forecast f from the
   fitted coefficients and its ranked features at t. Its interval endpoints for
   each c are f + q_lower(c)*sigma_i and f + q_upper(c)*sigma_i.
9. Upper-tail measure U_i is the average of the three upper endpoints.
   Lower-tail measure L_i is the average of the three lower endpoints.
10. Compute cross-sectional percentile ranks in [0,1] of f, U and L.
11. Long signal = 0.5*rank(f) + 0.5*rank(U). Short signal =
    0.5*(1 - rank(f)) + 0.5*(1 - rank(L)).
12. Long the 10% of stocks with the highest long signal and short the 10% with
    the highest short signal. If a stock falls in both, drop it from both legs.
13. Weights: each long stock gets +1/N_long and each short stock gets
    -1/N_short, so gross exposure is 2 and net exposure is 0. Hold until the
    next month-end; there is no cash leg.

Implementation notes
* Month-ends are the last row of each calendar month in the window; the
  decision date t is the last row. (At the engine's forced first decision,
  which is not a month-end, t's row stands in for the current month-end.)
* A stock is "available" at a feature date s if its closes over the 253
  sessions ending at s (s-252 .. s) are all present and positive and its
  sigma > 0. A training observation also needs a close at the next month-end.
  Ranks and the cross-sectional demeaning are computed per month on exactly
  the available stocks.
* Percentile ranks use average ranks for ties, mapped linearly so the lowest
  is 0 and the highest 1 ((rank-1)/(n-1)); centred ranks subtract 0.5.
* VOL uses the sample standard deviation (ddof=1) of the 63 daily returns.
* Training months: month-ends before t whose next month-end is at or before t
  and that have 252 prior sessions in the window; the most recent 12 are used.
  lookback = 500 (the index-universe maximum) gives about 10 such months; if
  fewer than 6 exist, no positions are held.
* OLS by numpy lstsq; quantiles by np.quantile (linear interpolation).
* Leg size is floor(0.1*N), at least 1; ties are broken by ticker. Overlaps
  are removed after selection without refilling.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WIN = 21
MOM_WIN = 252
VOL_WIN = 63
MAX_TRAIN_MONTHS = 12
MIN_TRAIN_MONTHS = 6
COVERAGES = (0.50, 0.80, 0.90)
LEG_FRACTION = 0.10


def _rank01(x: np.ndarray) -> np.ndarray:
    n = len(x)
    if n < 2:
        return np.full(n, 0.5)
    r = pd.Series(x).rank(method="average").to_numpy(dtype=float)
    return (r - 1.0) / (n - 1.0)


def _features(arr: np.ndarray, p: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (available mask, centred-rankable raw feature matrix, sigma) at row p."""
    win = arr[p - MOM_WIN : p + 1]
    complete = np.isfinite(win).all(axis=0) & (win > 0).all(axis=0)
    safe = np.where(complete[None, :], win, 1.0)
    last = safe[-1]
    r1 = last / safe[-1 - SHORT_WIN] - 1.0
    mom = safe[-1 - SHORT_WIN] / safe[0] - 1.0
    tail = safe[-VOL_WIN - 1 :]
    rets = tail[1:] / tail[:-1] - 1.0
    vol = rets.std(axis=0, ddof=1)
    sigma = vol * math.sqrt(SHORT_WIN)
    mask = complete & np.isfinite(sigma) & (sigma > 0)
    raw = np.column_stack([r1, mom, vol])
    return mask, raw, sigma


def _ranked(raw: np.ndarray) -> np.ndarray:
    return np.column_stack([_rank01(raw[:, k]) - 0.5 for k in range(raw.shape[1])])


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n_rows = len(prices)
        if n_rows < MOM_WIN + 1:
            return {}
        arr = prices.to_numpy(dtype=float)
        tickers = list(prices.columns)

        # Month-end row positions (last row of each calendar month); last is t.
        periods = prices.index.to_period("M")
        pos = pd.Series(np.arange(n_rows), index=periods)
        me = pos.groupby(level=0).last().to_numpy()
        pairs = [(int(me[i]), int(me[i + 1])) for i in range(len(me) - 1) if me[i] >= MOM_WIN]
        pairs = pairs[-MAX_TRAIN_MONTHS:]
        if len(pairs) < MIN_TRAIN_MONTHS:
            return {}

        xs, ys, sigs = [], [], []
        for p, nx in pairs:
            mask, raw, sigma = _features(arr, p)
            nxt = arr[nx]
            ok = mask & np.isfinite(nxt) & (nxt > 0)
            if ok.sum() < 2:
                continue
            target = nxt[ok] / arr[p][ok] - 1.0
            xs.append(_ranked(raw[ok]))
            ys.append(target - target.mean())
            sigs.append(sigma[ok])
        if len(xs) < MIN_TRAIN_MONTHS:
            return {}
        X = np.vstack(xs)
        y = np.concatenate(ys)
        sig_train = np.concatenate(sigs)
        A = np.column_stack([np.ones(len(X)), X])
        if len(A) <= A.shape[1]:
            return {}
        beta = np.linalg.lstsq(A, y, rcond=None)[0]
        std_err = (y - A @ beta) / sig_train
        q_lo = [float(np.quantile(std_err, (1 - c) / 2)) for c in COVERAGES]
        q_hi = [float(np.quantile(std_err, (1 + c) / 2)) for c in COVERAGES]

        # Current cross-section at t.
        mask, raw, sigma = _features(arr, n_rows - 1)
        idx = np.flatnonzero(mask)
        if len(idx) < 2:
            return {}
        Xt = np.column_stack([np.ones(len(idx)), _ranked(raw[idx])])
        f = Xt @ beta
        s = sigma[idx]
        upper = np.mean([f + q * s for q in q_hi], axis=0)
        lower = np.mean([f + q * s for q in q_lo], axis=0)
        rf, ru, rl = _rank01(f), _rank01(upper), _rank01(lower)
        names = [tickers[i] for i in idx]
        long_sig = pd.Series(0.5 * rf + 0.5 * ru, index=names).sort_index()
        short_sig = pd.Series(0.5 * (1 - rf) + 0.5 * (1 - rl), index=names).sort_index()

        k = max(1, int(math.floor(LEG_FRACTION * len(names))))
        longs = list(long_sig.sort_values(ascending=False, kind="stable").index[:k])
        shorts = list(short_sig.sort_values(ascending=False, kind="stable").index[:k])
        both = set(longs) & set(shorts)
        longs = [t for t in longs if t not in both]
        shorts = [t for t in shorts if t not in both]

        out: dict[str, float] = {}
        for t in longs:
            out[t] = 1.0 / len(longs)
        for t in shorts:
            out[t] = -1.0 / len(shorts)
        return out
