"""Quantile combination forecast timing of SPY.

Paper: Lima, L. R. and Meng, F. (2016), "Out-of-Sample Return Predictability:
A Quantile Combination Approach", Journal of Applied Econometrics.
doi:10.1002/jae.2549

Rules (meta.json "rules"):
1. At each week-end session, build a weekly series of closing prices from the
   available history (about 130 weeks). The target is SPY's next-week return.
2. Predictors, all known at the week-end: SPY 4-, 13- and 26-week returns; SPY
   4-week realised volatility of weekly returns; TLT 13-week return; and the
   HYG minus IEF 13-week return difference.
3. Standardise each predictor over the window. Run LASSO (coordinate descent,
   300 iterations, penalty 0.1 on standardised variables, target demeaned) of
   the weekly SPY return on the predictors lagged one week. Keep predictors with
   a non-zero coefficient. If none survive, the forecast is the window mean return.
4. For each tau in {0.1, 0.2, ..., 0.9}, fit a linear quantile regression of the
   next-week SPY return on the selected predictors, with an intercept. Use
   iteratively reweighted least squares with 50 iterations and a weight floor of
   1e-4 on residuals. Evaluate each fitted model at the latest predictor values.
5. The combined forecast is the equal-weight average of the nine quantile forecasts.
6. If the combined forecast is above 0, set SPY weight to +1.0. Otherwise set it
   to -1.0. TLT, HYG and IEF always have weight 0, and there is no cash leg.
7. Expect the strategy to be short or out of its long position a meaningful
   share of the time, since the forecast flips sign with trend and volatility.

Implementation notes
* Weekly closes are the last close of each calendar week in the window (the
  decision date's close is the latest row); rows with any NaN are dropped and
  only the last 130 weekly closes are used. lookback = 700 sessions (~140 weeks).
* Regression rows pair predictors at week t with SPY's return from t to t+1;
  the latest week (no target yet) supplies the predictor values for the forecast.
* "4-week realised volatility" is read as the sample standard deviation of the
  last 4 weekly SPY returns.
* Standardisation uses the mean and population std of the regression rows; a
  predictor with zero std is set to 0 (never selected).
* LASSO objective: (1/2n)||y - y_mean - Zb||^2 + 0.1 * ||b||_1, solved by
  cyclic coordinate descent from b = 0. The target is demeaned but not scaled,
  as the rule says, so with weekly returns the penalty is strong and often no
  predictor survives; the forecast then is the window mean return.
* Quantile regression (on the standardised selected predictors plus an
  intercept): start from least squares, then 50 IRLS steps with weights
  (tau if r >= 0 else 1 - tau) / max(|r|, 1e-4), each solved by weighted least
  squares with a ridge of 1e-8.
* With fewer than 60 regression rows (or a non-finite latest predictor), the
  current position is kept; with no position, SPY is held long at 1.0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_WEEKS = 130
MIN_OBS = 60
LASSO_PENALTY = 0.1
LASSO_ITERS = 300
TAUS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
IRLS_ITERS = 50
RESID_FLOOR = 1e-4
RIDGE = 1e-8


def _lasso(z: np.ndarray, y: np.ndarray) -> np.ndarray:
    n, k = z.shape
    b = np.zeros(k)
    yc = y - y.mean()
    resid = yc.copy()
    denom = (z ** 2).sum(axis=0) / n
    for _ in range(LASSO_ITERS):
        for j in range(k):
            if denom[j] <= 0.0:
                b[j] = 0.0
                continue
            rho = float(z[:, j] @ (resid + z[:, j] * b[j])) / n
            new = np.sign(rho) * max(abs(rho) - LASSO_PENALTY, 0.0) / denom[j]
            resid = resid - z[:, j] * (new - b[j])
            b[j] = new
    return b


def _wls(a: np.ndarray, y: np.ndarray, w: np.ndarray) -> np.ndarray:
    aw = a * w[:, None]
    lhs = a.T @ aw + RIDGE * np.eye(a.shape[1])
    return np.linalg.solve(lhs, aw.T @ y)


def _quantile_fit(a: np.ndarray, y: np.ndarray, tau: float) -> np.ndarray:
    beta = _wls(a, y, np.ones(len(y)))
    for _ in range(IRLS_ITERS):
        r = y - a @ beta
        w = np.where(r >= 0.0, tau, 1.0 - tau) / np.maximum(np.abs(r), RESID_FLOOR)
        beta = _wls(a, y, w)
    return beta


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT", "HYG", "IEF"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        weekly = prices.groupby(prices.index.to_period("W")).last().dropna().iloc[-MAX_WEEKS:]
        spy = weekly["SPY"]
        ret = spy.pct_change()
        feats = pd.DataFrame({
            "spy_r4": spy.pct_change(4),
            "spy_r13": spy.pct_change(13),
            "spy_r26": spy.pct_change(26),
            "spy_vol4": ret.rolling(4).std(),
            "tlt_r13": weekly["TLT"].pct_change(13),
            "credit_r13": weekly["HYG"].pct_change(13) - weekly["IEF"].pct_change(13),
        })
        target = ret.shift(-1)
        train = feats.notna().all(axis=1) & target.notna()
        x = feats[train].to_numpy(dtype=float)
        y = target[train].to_numpy(dtype=float)
        x_now = feats.iloc[-1].to_numpy(dtype=float)

        if len(y) < MIN_OBS or not np.all(np.isfinite(x_now)):
            if "SPY" in ctx.holdings:
                return None
            return {"SPY": 1.0, "TLT": 0.0, "HYG": 0.0, "IEF": 0.0}

        mu = x.mean(axis=0)
        sd = x.std(axis=0)
        safe_sd = np.where(sd > 0.0, sd, 1.0)
        z = np.where(sd > 0.0, (x - mu) / safe_sd, 0.0)
        z_now = np.where(sd > 0.0, (x_now - mu) / safe_sd, 0.0)

        selected = np.abs(_lasso(z, y)) > 0.0
        if not selected.any():
            forecast = float(y.mean())
        else:
            a = np.column_stack([np.ones(len(y)), z[:, selected]])
            a_now = np.concatenate([[1.0], z_now[selected]])
            forecasts = [float(a_now @ _quantile_fit(a, y, tau)) for tau in TAUS]
            forecast = float(np.mean(forecasts))

        spy_weight = 1.0 if np.isfinite(forecast) and forecast > 0.0 else -1.0
        return {"SPY": spy_weight, "TLT": 0.0, "HYG": 0.0, "IEF": 0.0}
