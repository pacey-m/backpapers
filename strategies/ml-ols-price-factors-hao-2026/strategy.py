"""Pooled-OLS stock ranking on price-based anomaly characteristics.

Paper: Hao, Y. (2026), "Machine Learning and Stock Return Predictability:
Out-of-Sample Evidence from China's Growth Boards", Financial Economics
Research 3(8), 131-150. doi:10.70267/fer.v3n8.131150

Rules (meta.json "rules"):
1. Universe: on each decision date, the S&P 500 members of that date. Compute
   daily simple returns from adjusted closes.
2. Month-ends are the last session of each calendar month in the price history.
   The strategy rebalances at each month-end.
3. For a given month-end m and stock i, characteristics are computed only if the
   stock has valid closes on all of the last 253 sessions up to and including m;
   otherwise the stock is excluded for that month-end.
4. The market return each day is the equal-weighted mean daily return of all
   stocks with a valid return that day.
5. Characteristics at month-end m (sessions counted back from m). REV_1M is the
   cumulative return over the last 21 sessions. MOM_12_1 is the return from the
   close 252 sessions before m to the close 21 sessions before m. IVOL_21 is the
   standard deviation of residuals from an OLS regression, with intercept, of
   the stock's last 21 daily returns on the market return. MAX_21 is the maximum
   daily return over the last 21 sessions and MIN_21 the minimum.
6. More characteristics at month-end m. DS_VOL_21 is the square root of the mean
   of squared negative daily returns over the last 21 sessions, counting
   non-negative days as 0. RSV_21 is (sum of squared negative returns minus sum
   of squared positive returns) divided by the sum of all squared returns over
   the last 21 sessions, set to 0 if the denominator is 0. COSKEW_60 is
   mean[(r_i - mean r_i)(r_m - mean r_m)^2] / (std(r_i) * var(r_m)) over the
   last 60 sessions. DIST_52W is close at m divided by the maximum close over
   the last 252 sessions, minus 1.
7. Preprocessing: at each month-end, convert each characteristic into a
   cross-sectional rank among the eligible stocks and map it linearly to
   [-1, 1] as 2*(rank-1)/(n-1) - 1, using average ranks for ties. A missing
   value is set to 0.
8. Target: for month-end m, the return of each stock from the close at m to the
   close at the next month-end, minus the equal-weighted mean of that return
   across the stocks eligible at m. Only stocks with a valid close at both
   dates enter.
9. Training set: all past month-ends in the available history for which both
   characteristics and the target exist, so the target month must have ended on
   or before the current decision date. Pool all (stock, month) observations
   and fit OLS with an intercept on the 9 rank characteristics.
10. If fewer than 6 training months are available, return no positions.
11. Prediction: compute the 9 rank characteristics at the current month-end and
    apply the fitted coefficients to get each stock's forecast.
12. Sort eligible stocks by forecast into quintiles. Long the top quintile with
    equal weights summing to +1. Short the bottom quintile with equal weights
    summing to -1. Gross 2, net 0. Hold until the next month-end.

Implementation notes
* lookback = 500 sessions, the most the SP500 universe allows (Alpaca prices
  from 2016). With 253 sessions needed for features, this gives roughly 10-11
  training months instead of the ~20 the rules mention for a 700-session window;
  the rule "all past month-ends in the available history" is followed as is.
* A valid close is a finite, positive price. Returns are P[t]/P[t-1] - 1; a
  non-finite return counts as missing.
* The decision date (last row) is the current month-end. The engine's forced
  first decision is not a true month-end: there the last row stands in for the
  current month-end, and a training month is used only if its target ends at a
  completed month-end (so the month that ends at the forced date is not used).
* "Last 252 sessions" for DIST_52W are the 252 closes ending at m. IVOL uses
  ddof=1 for the residual standard deviation; COSKEW_60 uses population
  moments (std and var with ddof=0). Undefined values (zero variance) are
  missing and ranked as 0.
* Ranks are taken over the eligible stocks with a non-missing value (n = their
  count); if n == 1 the rank maps to 0.
* A training month counts if it contributes at least one observation.
* Quintile size is floor(n/5) on each side; ties in the forecast are broken by
  ticker (ascending) for determinism.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HIST = 253          # closes required up to and including m
SHORT = 21          # short window (sessions)
LONG = 252          # 12-month window (sessions)
COSKEW_WIN = 60
MIN_TRAIN_MONTHS = 6
N_FEATURES = 9


def _rank_map(raw: np.ndarray) -> np.ndarray:
    """Rank each column to [-1, 1] (average ties); missing -> 0."""
    out = np.zeros_like(raw)
    for j in range(raw.shape[1]):
        s = pd.Series(raw[:, j])
        n = int(s.notna().sum())
        if n <= 1:
            continue
        r = s.rank(method="average").to_numpy(dtype=float)
        mapped = 2.0 * (r - 1.0) / (n - 1) - 1.0
        out[:, j] = np.where(np.isfinite(mapped), mapped, 0.0)
    return out


def _features(P: np.ndarray, R: np.ndarray, mkt: np.ndarray, p: int):
    """Eligible column indices and their ranked (n, 9) characteristics at row p."""
    window = P[p - HIST + 1:p + 1]
    valid = np.all(np.isfinite(window) & (window > 0), axis=0)
    idx = np.flatnonzero(valid)
    if idx.size == 0:
        return idx, np.zeros((0, N_FEATURES))
    Pw = P[:, idx]
    with np.errstate(divide="ignore", invalid="ignore"):
        rev = Pw[p] / Pw[p - SHORT] - 1.0
        mom = Pw[p - SHORT] / Pw[p - LONG] - 1.0

        r21 = R[p - SHORT + 1:p + 1][:, idx]
        m21 = mkt[p - SHORT + 1:p + 1]
        dm = m21 - m21.mean()
        var_m = float((dm ** 2).sum())
        if var_m > 0 and np.all(np.isfinite(m21)):
            ri_mean = r21.mean(axis=0)
            beta = (dm[:, None] * (r21 - ri_mean)).sum(axis=0) / var_m
            alpha = ri_mean - beta * m21.mean()
            resid = r21 - alpha - beta * m21[:, None]
            ivol = resid.std(axis=0, ddof=1)
        else:
            ivol = np.full(idx.size, np.nan)

        mx = r21.max(axis=0)
        mn = r21.min(axis=0)
        neg2 = np.minimum(r21, 0.0) ** 2
        pos2 = np.maximum(r21, 0.0) ** 2
        dsvol = np.sqrt(neg2.mean(axis=0))
        tot2 = (r21 ** 2).sum(axis=0)
        rsv = np.where(tot2 > 0, (neg2.sum(axis=0) - pos2.sum(axis=0)) / np.where(tot2 > 0, tot2, 1.0), 0.0)

        r60 = R[p - COSKEW_WIN + 1:p + 1][:, idx]
        m60 = mkt[p - COSKEW_WIN + 1:p + 1]
        di = r60 - r60.mean(axis=0)
        dm60 = m60 - m60.mean()
        num = (di * (dm60 ** 2)[:, None]).mean(axis=0)
        den = di.std(axis=0, ddof=0) * float(dm60.var(ddof=0))
        coskew = np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)

        dist = Pw[p] / Pw[p - LONG + 1:p + 1].max(axis=0) - 1.0

    raw = np.column_stack([rev, mom, ivol, mx, mn, dsvol, rsv, coskew, dist]).astype(float)
    raw = np.where(np.isfinite(raw), raw, np.nan)
    return idx, _rank_map(raw)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        tickers = np.array([str(c) for c in prices.columns])
        P = prices.to_numpy(dtype=float, copy=True)
        T = P.shape[0]
        if T < HIST:
            return {}

        # Daily simple returns and equal-weighted market return.
        R = np.full_like(P, np.nan)
        with np.errstate(divide="ignore", invalid="ignore"):
            R[1:] = P[1:] / P[:-1] - 1.0
        R = np.where(np.isfinite(R), R, np.nan)
        ok = np.isfinite(R)
        cnt = ok.sum(axis=1)
        tot = np.where(ok, R, 0.0).sum(axis=1)
        mkt = np.where(cnt > 0, tot / np.maximum(cnt, 1), np.nan)

        # Month-end row positions (last session of each calendar month).
        periods = pd.Series(np.arange(T), index=prices.index).groupby(prices.index.to_period("M")).last()
        me = [int(x) for x in periods.to_numpy()]
        cur = me[-1]  # the decision date

        # Training set.
        Xs, ys, months = [], [], 0
        for k in range(len(me) - 1):
            p, q = me[k], me[k + 1]
            if p < HIST - 1:
                continue
            if q == cur and not ctx.is_month_end:
                continue  # target month not yet completed
            idx, X = _features(P, R, mkt, p)
            if idx.size == 0:
                continue
            with np.errstate(divide="ignore", invalid="ignore"):
                ret = P[q, idx] / P[p, idx] - 1.0
            good = np.isfinite(ret) & np.isfinite(P[q, idx]) & (P[q, idx] > 0)
            if not good.any():
                continue
            y = ret[good] - ret[good].mean()
            Xs.append(X[good])
            ys.append(y)
            months += 1

        if months < MIN_TRAIN_MONTHS:
            return {}

        X_train = np.vstack(Xs)
        y_train = np.concatenate(ys)
        A = np.column_stack([np.ones(X_train.shape[0]), X_train])
        coef = np.linalg.lstsq(A, y_train, rcond=None)[0]

        # Prediction at the current month-end.
        idx, X_now = _features(P, R, mkt, cur)
        n = idx.size
        q_size = n // 5
        if q_size == 0:
            return {}
        forecast = coef[0] + X_now @ coef[1:]
        names = tickers[idx]
        order = np.lexsort((names, forecast))  # by forecast, ties by ticker
        bottom = names[order[:q_size]]
        top = names[order[-q_size:]]

        w = 1.0 / q_size
        out: dict[str, float] = {str(t): float(w) for t in top}
        for t in bottom:
            out[str(t)] = float(-w)
        return out
