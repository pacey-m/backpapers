"""Combination forecast of corporate bond excess returns (iterated combination, simplified).

Paper: Lin, H., Wu, C. and Zhou, G. (2017), "Forecasting Corporate Bond Returns
with a Large Set of Predictors: An Iterated Combination Approach", Management
Science. doi:10.1287/mnsc.2017.2734

Rules (meta.json "rules"):
1. Decide on the last session of each week. The target is the next week's return
   of HYG minus the next week's return of IEF, using weekly closes (last session
   of each week) from the available history of about 700 sessions.
2. Build 6 predictors at each week-end, each computed from a 4-week window
   (4-week change in the case of ^VIX): (1) SPY 4-week return; (2) HYG minus IEF
   4-week return; (3) LQD minus IEF 4-week return; (4) IEF minus SHY 4-week
   return; (5) TLT 4-week return; (6) 4-week change in log ^VIX.
3. For each predictor, run a univariate OLS regression of the next-week
   HYG-minus-IEF return on the predictor value at the previous week-end, using
   the most recent 100 weekly observations that are fully known, excluding the
   current week's unrealised return. Use the fitted model to forecast the next
   week from the current predictor value.
4. Iterated combination step (simplified): take the equal-weighted mean of the 6
   forecasts as the stage-1 combined forecast. Then regress the realised target
   on this combined forecast over the same window and use the fitted value from
   that regression as the final forecast.
5. If the final forecast is greater than 0, set weights HYG +0.5 and IEF -0.5.
   If it is less than or equal to 0, set HYG -0.5 and IEF +0.5. All other
   instruments have weight 0. Gross exposure is 1.
6. Trades execute at the next session's close. Skip trading until at least 60
   weekly observations are available.

Implementation notes
* Weekly closes are the last close of each calendar week in the window; the
  decision date's close is the latest weekly row. (The engine's forced first
  decision may fall mid-week; its latest close then stands in for the week-end.)
* Training pairs are (predictor at week k, HYG-IEF return from week k to k+1)
  for every week k whose next-week return is already known and all six
  predictors are defined; the most recent 100 such pairs form the window.
* Stage-1 combined values over the window are the mean of the six regressions'
  in-sample fitted values; the recalibration regression of the target on them
  is evaluated at the current stage-1 forecast.
* A predictor whose regression is degenerate (zero variance) or whose current
  value is missing is skipped. With fewer than 3 usable predictors, or fewer
  than 60 training weeks, the strategy returns None (keep current positions;
  flat before the first trade). If the recalibration regression is degenerate,
  the stage-1 forecast is used as the final forecast.
* ^VIX is a signal only and always has weight 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_WEEKS = 100
MIN_WEEKS = 60
HORIZON = 4
MIN_PREDICTORS = 3
LEG = 0.5


def _ols(x: np.ndarray, y: np.ndarray) -> tuple[float, float] | None:
    xm = float(x.mean())
    ym = float(y.mean())
    sxx = float(((x - xm) ** 2).sum())
    if not math.isfinite(sxx) or sxx <= 1e-20:
        return None
    beta = float(((x - xm) * (y - ym)).sum()) / sxx
    return ym - beta * xm, beta


class Strategy(BaseStrategy):
    universe = ["HYG", "IEF", "LQD", "SPY", "TLT", "SHY", "^VIX"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        wk = prices.groupby(prices.index.to_period("W")).last()
        r4 = wk / wk.shift(HORIZON) - 1.0
        X = pd.DataFrame({
            "spy": r4["SPY"],
            "hyg_ief": r4["HYG"] - r4["IEF"],
            "lqd_ief": r4["LQD"] - r4["IEF"],
            "ief_shy": r4["IEF"] - r4["SHY"],
            "tlt": r4["TLT"],
            "dlogvix": np.log(wk["^VIX"]).diff(HORIZON),
        })
        nxt = wk.shift(-1) / wk - 1.0
        y = (nxt["HYG"] - nxt["IEF"]).rename("y")

        train = X.iloc[:-1].join(y.iloc[:-1]).replace([np.inf, -np.inf], np.nan).dropna()
        train = train.iloc[-WINDOW_WEEKS:]
        if len(train) < MIN_WEEKS:
            return None

        y_tr = train["y"].to_numpy(dtype=float)
        x_now = X.iloc[-1]
        forecasts: list[float] = []
        fitted: list[np.ndarray] = []
        for col in X.columns:
            xv = float(x_now[col])
            if not math.isfinite(xv):
                continue
            x_tr = train[col].to_numpy(dtype=float)
            fit = _ols(x_tr, y_tr)
            if fit is None:
                continue
            a, b = fit
            forecasts.append(a + b * xv)
            fitted.append(a + b * x_tr)

        if len(forecasts) < MIN_PREDICTORS:
            return None

        stage1_now = float(np.mean(forecasts))
        stage1_hist = np.mean(np.vstack(fitted), axis=0)
        fit2 = _ols(stage1_hist, y_tr)
        final = stage1_now if fit2 is None else fit2[0] + fit2[1] * stage1_now
        if not math.isfinite(final):
            return None

        sign = 1.0 if final > 0.0 else -1.0
        return {
            "HYG": sign * LEG,
            "IEF": -sign * LEG,
            "LQD": 0.0,
            "SPY": 0.0,
            "TLT": 0.0,
            "SHY": 0.0,
            "^VIX": 0.0,
        }
