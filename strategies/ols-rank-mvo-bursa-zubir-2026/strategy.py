"""OLS stock ranking with a long-only mean-variance portfolio.

Paper: Zubir, A. S. M. and Wan Mohd Zamani, W. N. N. (2026), "Linear Stock
Rankings Survive Execution in a Thin Market: Forecasting, Selection, and Net
Performance on Bursa Malaysia", Asia-Pacific Journal of Financial Studies.
doi:10.1111/ajfs.70068

Rules (meta.json "rules"):
1. Universe: on each month-end decision date, the stocks in the S&P 500 on that
   date that have a complete closing-price history over the last 300 sessions.
2. Features, computed for each stock at a month-end date t from daily adjusted
   closes (a month is approximated as 21 sessions):
   - REV: 21-session return.
   - MOM: return from session t-252 to session t-21.
   - MOM6: return from session t-126 to session t-21.
   - VOL: standard deviation of daily returns over the last 63 sessions.
3. Feature cleaning: on each date, winsorise each feature cross-sectionally at
   the 1st and 99th percentiles, then z-score it (subtract the cross-sectional
   mean, divide by the cross-sectional standard deviation).
4. Training set: the 12 previous month-end dates t-1 ... t-12, using the S&P 500
   members at each of those dates. Each row pairs the features at that date with
   the stock's realised return over the following 21 sessions, which must be
   complete by the current date. The target is demeaned cross-sectionally at
   each date.
5. Model: pooled OLS with an intercept of the demeaned target on the four
   z-scored features, estimated with numpy least squares.
6. Forecast: apply the estimated coefficients to the current date's z-scored
   features. Rank all current eligible stocks by the forecast and keep the 50
   highest.
7. Covariance: daily return covariance of the 50 stocks over the last 126
   sessions, shrunk 50% toward its diagonal, multiplied by 21 to give monthly
   units.
8. Expected returns: the 50 stocks' OLS forecasts, shifted so their
   cross-sectional mean equals 0.01, so that only the ranking matters.
9. Optimisation: maximise mu'w - (gamma/2) w'Sigma w with gamma = 5, subject to
   w >= 0, sum(w) = 1 and w <= 0.10 per stock.
   - Projected gradient ascent: 500 iterations, step size
     1 / (gamma * largest eigenvalue of Sigma), starting from equal weights.
   - Project onto the capped simplex by bisection on the shift.
10. Holdings: weights of all other stocks are 0. Always 100% invested; no cash,
    no shorting.
11. Rebalancing: on the last session of each month; trades execute at the next
    session's close.

Implementation notes
* Month-end dates are the last session of each calendar month in the window;
  the current month (the decision date's) is excluded from training. Training
  uses the most recent prior month-ends whose features are computable (252
  sessions of history before them) and whose 21-session forward return ends at
  or before the decision date, up to 12 of them.
* lookback = 500 sessions, the most the index price history allows (data start
  in 2016). That window fits only about 10-11 qualifying training month-ends,
  not the full 12 (which would need ~550 sessions): a deliberate approximation.
* Past index membership is not exposed by the engine, so training rows at a past
  month-end use the stocks in today's index that have the needed prices at that
  date (stocks that left the index since then are missing from training).
* Training rows with any non-finite feature or target are dropped before the
  per-date winsorising, z-scoring and target demeaning. Percentiles use linear
  interpolation; standard deviations use ddof=1. A zero-dispersion feature is
  set to 0.
* Guards from the extraction notes: if no model can be fit (fewer than 5
  training rows) or no stock is eligible, nothing changes (None). If fewer than
  6 training months or fewer than 50 eligible stocks are available, the
  portfolio is equal-weighted over the top-ranked available stocks (at most 50).
* Ranking ties are broken by ticker. Bisection runs 100 iterations.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 300          # sessions of complete prices for eligibility
MONTH = 21
MOM_LONG = 252
MOM_SHORT = 126
VOL_WINDOW = 63
TRAIN_MONTHS = 12
MIN_TRAIN_MONTHS = 6
MIN_TRAIN_ROWS = 5
TOP_N = 50
COV_WINDOW = 126
SHRINK = 0.5
MU_MEAN = 0.01
GAMMA = 5.0
CAP = 0.10
ITERATIONS = 500
BISECTION_STEPS = 100


def _features(p: np.ndarray, r: np.ndarray, d: int) -> np.ndarray:
    """REV, MOM, MOM6, VOL at row d for every column (NaN where missing)."""
    with np.errstate(invalid="ignore", divide="ignore"):
        rev = p[d] / p[d - MONTH] - 1.0
        mom = p[d - MONTH] / p[d - MOM_LONG] - 1.0
        mom6 = p[d - MONTH] / p[d - MOM_SHORT] - 1.0
        vol = np.std(r[d - VOL_WINDOW:d], axis=0, ddof=1)  # returns ending at d
    return np.column_stack([rev, mom, mom6, vol])


def _clean(f: np.ndarray) -> np.ndarray:
    """Winsorise each column at 1%/99%, then z-score it."""
    out = np.zeros_like(f)
    for j in range(f.shape[1]):
        col = f[:, j]
        lo, hi = np.percentile(col, 1.0), np.percentile(col, 99.0)
        col = np.clip(col, lo, hi)
        sd = float(np.std(col, ddof=1)) if len(col) > 1 else 0.0
        if sd > 0.0 and np.isfinite(sd):
            out[:, j] = (col - col.mean()) / sd
    return out


def _project(v: np.ndarray) -> np.ndarray:
    """Project v onto {w : 0 <= w <= CAP, sum(w) = 1} by bisection on tau."""
    lo, hi = float(v.min()) - CAP, float(v.max())
    for _ in range(BISECTION_STEPS):
        tau = 0.5 * (lo + hi)
        if np.clip(v - tau, 0.0, CAP).sum() > 1.0:
            lo = tau
        else:
            hi = tau
    return np.clip(v - 0.5 * (lo + hi), 0.0, CAP)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        n = len(prices)
        if n < HISTORY:
            return None
        p = prices.to_numpy(dtype=float)
        with np.errstate(invalid="ignore", divide="ignore"):
            r = p[1:] / p[:-1] - 1.0
        r = np.where(np.isfinite(r), r, np.nan)
        tickers = np.asarray(prices.columns, dtype=object)

        # Prior month-ends (last session of each month, current month excluded).
        months = prices.index.year.to_numpy() * 12 + prices.index.month.to_numpy()
        ends = np.nonzero(months[:-1] != months[1:])[0]
        train_pos = ends[(ends >= MOM_LONG) & (ends + MONTH <= n - 1)][-TRAIN_MONTHS:]

        xs, ys, n_months = [], [], 0
        for d in train_pos:
            f = _features(p, r, int(d))
            with np.errstate(invalid="ignore", divide="ignore"):
                y = p[d + MONTH] / p[d] - 1.0
            ok = np.isfinite(f).all(axis=1) & np.isfinite(y)
            if ok.sum() < 3:
                continue
            xs.append(_clean(f[ok]))
            ys.append(y[ok] - y[ok].mean())
            n_months += 1
        if n_months == 0 or sum(len(y) for y in ys) < MIN_TRAIN_ROWS:
            return None
        x_train = np.vstack(xs)
        x_train = np.column_stack([np.ones(len(x_train)), x_train])
        beta = np.linalg.lstsq(x_train, np.concatenate(ys), rcond=None)[0]

        # Current eligible stocks and their forecasts.
        eligible = np.isfinite(p[-HISTORY:]).all(axis=0)
        f_now = _features(p, r, n - 1)
        eligible &= np.isfinite(f_now).all(axis=1)
        if eligible.sum() < 3:
            return None
        z_now = _clean(f_now[eligible])
        forecast = np.column_stack([np.ones(len(z_now)), z_now]) @ beta
        ranked = pd.DataFrame({"f": forecast, "t": tickers[eligible]}).sort_values(
            ["f", "t"], ascending=[False, True]
        )
        top = ranked.iloc[:TOP_N]
        names = list(top["t"])

        if n_months < MIN_TRAIN_MONTHS or len(names) < TOP_N:
            return {t: 1.0 / len(names) for t in names}

        cols = [prices.columns.get_loc(t) for t in names]
        cov = np.cov(r[-COV_WINDOW:, cols], rowvar=False, ddof=1)
        sigma = (SHRINK * cov + (1.0 - SHRINK) * np.diag(np.diag(cov))) * MONTH
        f_top = top["f"].to_numpy(dtype=float)
        mu = f_top - f_top.mean() + MU_MEAN

        lam = float(np.linalg.eigvalsh(sigma).max())
        if not np.isfinite(lam) or lam <= 0.0:
            return {t: 1.0 / len(names) for t in names}
        step = 1.0 / (GAMMA * lam)
        w = np.full(len(names), 1.0 / len(names))
        for _ in range(ITERATIONS):
            w = _project(w + step * (mu - GAMMA * sigma @ w))
        return {t: float(wi) for t, wi in zip(names, w) if wi > 0.0}
