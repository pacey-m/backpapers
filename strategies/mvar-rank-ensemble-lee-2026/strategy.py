"""Multi-View Asset Rotation (MVAR): rank-combined forecasts, top 4 of 11 ETFs.

Paper: Lee, S. (2026), "Multi-View Asset Rotation (MVAR): Combining Forecasts
for Cross-Asset Allocation", SSRN Working Paper. doi:10.2139/ssrn.7770281

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, IWM, EFA, EEM, VNQ, TLT, IEF, LQD, GLD, DBC. Rebalance at
   the last session of each month using all available price history in the
   window (up to about 700 sessions).
2. Month-end prices: take the adjusted close of the last session of each
   calendar month in the window, including the current decision date as the
   latest month-end. Monthly returns are log returns between consecutive
   month-end closes.
3. View 1 (pooled ridge regression, the machine-learning stand-in): for every
   asset and every past month-end t, build five features: log returns over the
   last 1, 3, 6 and 12 months ending at t, and the standard deviation of daily
   log returns over the 63 sessions ending at t. The target is the asset's log
   return over the following month (t to t+1), minus that month's
   cross-sectional mean target across the 11 assets. Use as training rows every
   (asset, month) pair where all features and the target exist. Z-score each
   feature using the mean and standard deviation of the pooled training rows.
   Fit ridge regression with penalty 10 and an unpenalised intercept. Compute
   the features at the current month-end, z-score them with the training
   statistics, and predict. If there are fewer than 12 training months, skip
   this view.
4. View 2 (per-asset AR(1), the time-series-model stand-in): for each asset,
   regress its monthly log return on its previous month's log return (OLS with
   intercept), using all consecutive monthly return pairs in the window. The
   forecast is intercept + slope x the latest monthly return. If an asset has
   fewer than 12 pairs, skip this view for all assets.
5. View 3 (trend extrapolation): for each asset, regress the log adjusted close
   on a time index (0, 1, 2, ...) over the last 252 sessions. The forecast is
   the OLS slope.
6. Within each available view, rank the 11 assets by forecast: rank 11 for the
   highest forecast, 1 for the lowest; tied forecasts get the average rank.
   Combined score = average of the asset's ranks across the available views.
7. Select the 4 assets with the highest combined score. Break remaining ties by
   the higher 12-month log return. Give each selected asset a weight of 0.25 and
   every other asset 0. The portfolio is always fully invested, long-only, and
   holds no cash.
8. Weights are held until the next month-end.

Implementation notes
* Month-end closes are the closes on the last session of each calendar month in
  the window; the decision date is always the latest one (the engine's forced
  first decision is not a month-end, so its close stands in).
* 63-session volatility uses the sample standard deviation (ddof=1) of daily
  log returns and needs 63 daily returns ending at t. Training z-scores use the
  population standard deviation (ddof=0) of the pooled rows; a feature with zero
  training std gets z-score 0.
* Ridge intercept is handled by centering the z-scored features and the target;
  only the slopes are penalised (penalty 10). "Training months" = distinct
  month-ends with at least one training row.
* The cross-sectional mean target uses every asset whose next-month return
  exists. Views rank only assets with a finite forecast; the combined score
  averages the ranks an asset has. No view available: rank by 12-month log
  return. Final ties after the 12-month return are broken by ticker name.
* Assets without a valid latest price are excluded; if fewer than 4 assets are
  valid, the weight is split equally among those that are.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_HOLD = 4
RIDGE_PENALTY = 10.0
MOM_MONTHS = (1, 3, 6, 12)
VOL_WINDOW = 63
TREND_WINDOW = 252
MIN_TRAIN_MONTHS = 12
MIN_AR_PAIRS = 12


def _ridge_view(lp: pd.DataFrame, me: pd.DataFrame) -> pd.Series | None:
    vol = lp.diff().rolling(VOL_WINDOW).std().loc[me.index]
    feats = [me - me.shift(k) for k in MOM_MONTHS] + [vol]
    fwd = me.shift(-1) - me
    target = fwd.sub(fwd.mean(axis=1), axis=0)

    X = np.stack([f.to_numpy(dtype=float) for f in feats], axis=-1)  # (months, assets, 5)
    Y = target.to_numpy(dtype=float)
    mask = np.isfinite(X).all(axis=-1) & np.isfinite(Y)
    if int(mask.any(axis=1).sum()) < MIN_TRAIN_MONTHS:
        return None

    Xt, yt = X[mask], Y[mask]
    mu, sd = Xt.mean(axis=0), Xt.std(axis=0)
    safe = np.where(sd > 0, sd, 1.0)
    Z = np.where(sd > 0, (Xt - mu) / safe, 0.0)
    zm, ym = Z.mean(axis=0), float(yt.mean())
    Zc, yc = Z - zm, yt - ym
    beta = np.linalg.solve(Zc.T @ Zc + RIDGE_PENALTY * np.eye(Z.shape[1]), Zc.T @ yc)
    b0 = ym - float(zm @ beta)

    x_now = X[-1]
    z_now = np.where(sd > 0, (x_now - mu) / safe, 0.0)
    pred = b0 + z_now @ beta
    return pd.Series(pred, index=me.columns).dropna()


def _ar1_view(me: pd.DataFrame) -> pd.Series | None:
    r = me.diff()
    x_all, y_all = r.shift(1), r
    out = {}
    for c in me.columns:
        ok = np.isfinite(x_all[c].to_numpy()) & np.isfinite(y_all[c].to_numpy())
        if int(ok.sum()) < MIN_AR_PAIRS:
            return None
        x = x_all[c].to_numpy()[ok]
        y = y_all[c].to_numpy()[ok]
        xm, ymean = x.mean(), y.mean()
        sxx = float(((x - xm) ** 2).sum())
        slope = float(((x - xm) * (y - ymean)).sum()) / sxx if sxx > 0 else 0.0
        intercept = ymean - slope * xm
        last = r[c].iloc[-1]
        if np.isfinite(last):
            out[c] = float(intercept + slope * last)
    return pd.Series(out, dtype=float)


def _trend_view(lp: pd.DataFrame) -> pd.Series | None:
    tail = lp.iloc[-TREND_WINDOW:]
    if len(tail) < TREND_WINDOW:
        return None
    t = np.arange(len(tail), dtype=float)
    tc = t - t.mean()
    out = {}
    for c in tail.columns:
        y = tail[c].to_numpy(dtype=float)
        if np.isfinite(y).all():
            out[c] = float((tc * (y - y.mean())).sum() / (tc ** 2).sum())
    return pd.Series(out, dtype=float) if out else None


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "IWM", "EFA", "EEM", "VNQ", "TLT", "IEF", "LQD", "GLD", "DBC"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        result = {t: 0.0 for t in self.universe}
        lp_all = np.log(prices.where(prices > 0))
        last = lp_all.iloc[-1]
        valid = [t for t in self.universe if t in lp_all.columns and np.isfinite(last[t])]
        if not valid:
            return result
        if len(valid) < N_HOLD:
            return {t: (1.0 / len(valid) if t in valid else 0.0) for t in self.universe}

        lp = lp_all[valid]
        me_dates = prices.index.to_series().groupby(prices.index.to_period("M")).last()
        me = lp.loc[me_dates.to_numpy()]

        mom12 = (me.iloc[-1] - me.iloc[-13]) if len(me) >= 13 else pd.Series(np.nan, index=valid)

        views = [_ridge_view(lp, me), _ar1_view(me), _trend_view(lp)]
        ranks = [v.rank(method="average") for v in views if v is not None and len(v) > 0]
        if ranks:
            score = pd.concat(ranks, axis=1).mean(axis=1).reindex(valid)
        else:
            score = mom12.rank(method="average")

        table = pd.DataFrame({"score": score, "mom12": mom12.reindex(valid), "ticker": valid}, index=valid)
        table = table.sort_values(
            by=["score", "mom12", "ticker"], ascending=[False, False, True], na_position="last"
        )
        for t in table.index[:N_HOLD]:
            result[t] = 1.0 / N_HOLD
        return result
