"""Size/value rotation from combined return forecasts.

Paper: Kong, A., Rapach, D. E., Strauss, J. and Zhou, G. (2011), "Predicting
Market Components Out of Sample: Asset Allocation Implications", The Journal of
Portfolio Management 37(4). doi:10.3905/jpm.2011.37.4.029

Rules (meta.json "rules"):
1. The traded set is six ETFs: IWF, IWB, IWD, IWO, IWM and IWN. SPY, TLT, LQD,
   ^TNX and ^IRX are signal-only and always have weight 0.
2. Decide on the last session of each month, using only data up to and including
   that date. Take month-end values as the last available close of each calendar
   month in the price window (up to about 700 sessions).
3. Monthly return of an ETF = month-end close divided by the previous month-end
   close, minus 1.
4. At each month-end s, build 12 predictors: (1-6) the month-s return of each of
   the six traded ETFs; (7) the ^IRX month-end level; (8) the ^TNX month-end
   level; (9) the term spread, ^TNX minus ^IRX; (10) the month-s return of TLT;
   (11) the default return spread, the month-s return of LQD minus that of TLT;
   (12) the stock variance, the sum of squared daily simple returns of SPY
   within month s.
5. For each traded ETF i and each predictor k, fit by OLS with an intercept:
   return of ETF i in month s+1 = a + b * predictor k at month-end s, using every
   month pair in the window where both values exist. The latest usable pair ends
   at the current month-end t.
6. Each regression's forecast for month t+1 is a + b * predictor k at month-end
   t. If a predictor has zero variance in the window, its forecast is the mean of
   the dependent variable.
7. The combined forecast of ETF i is the simple average of its 12 individual
   forecasts.
8. If fewer than 24 month pairs are available, hold no positions.
9. Rank the six ETFs by combined forecast. Give the two highest a weight of +0.5
   each, the two lowest -0.5 each, and the middle two 0. Gross exposure is 2 and
   net exposure is 0.
10. Hold the weights until the next month-end.

Implementation notes
* ^TNX and ^IRX are forward-filled over missing days before sampling; their
  levels are used as quoted.
* The first month in the window has no return and possibly a partial SPY
  variance, so it is left out of the regressions.
* The 24-pair minimum counts complete pairs and applies to every regression: if
  any of them has fewer, no positions are held. The same applies if a current
  predictor value is missing, since all 12 forecasts are then not available.
* Ranking ties are broken by the order IWF, IWB, IWD, IWO, IWM, IWN.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = ["IWF", "IWB", "IWD", "IWO", "IWM", "IWN"]
MIN_PAIRS = 24
N_LONG = 2
N_SHORT = 2
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["IWF", "IWB", "IWD", "IWO", "IWM", "IWN",
                "SPY", "TLT", "LQD", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_end = prices.groupby(months).last()
        yields = prices[["^TNX", "^IRX"]].ffill().groupby(months).last()
        returns = month_end / month_end.shift(1) - 1.0

        spy = prices["SPY"].dropna()
        spy_daily = spy / spy.shift(1) - 1.0
        stock_var = (spy_daily ** 2).groupby(spy_daily.index.to_period("M")).sum(min_count=1)

        predictors = returns[TRADED].copy()
        predictors["tbill"] = yields["^IRX"]
        predictors["tnote"] = yields["^TNX"]
        predictors["term"] = yields["^TNX"] - yields["^IRX"]
        predictors["bond"] = returns["TLT"]
        predictors["default"] = returns["LQD"] - returns["TLT"]
        predictors["svar"] = stock_var

        # Drop the first month of the window (no return, partial variance).
        x_all = predictors.iloc[1:]
        y_all = returns[TRADED].iloc[1:]
        if len(x_all) <= MIN_PAIRS:
            return {}

        forecasts: dict[str, float] = {}
        for ticker in TRADED:
            # Predictor at month-end s is paired with the return of month s+1.
            y = y_all[ticker].to_numpy(dtype=float)[1:]
            individual: list[float] = []
            for name in x_all.columns:
                values = x_all[name].to_numpy(dtype=float)
                x = values[:-1]
                current = values[-1]
                valid = np.isfinite(x) & np.isfinite(y)
                if int(valid.sum()) < MIN_PAIRS or not np.isfinite(current):
                    return {}
                individual.append(_forecast(x[valid], y[valid], float(current)))
            forecasts[ticker] = float(np.mean(individual))

        # Stable sort: ties keep the order of TRADED.
        ranked = sorted(TRADED, key=lambda t: -forecasts[t])
        target = {t: 0.0 for t in TRADED}
        for t in ranked[:N_LONG]:
            target[t] = LEG_WEIGHT
        for t in ranked[-N_SHORT:]:
            target[t] = -LEG_WEIGHT
        return target


def _forecast(x: np.ndarray, y: np.ndarray, current: float) -> float:
    """OLS forecast a + b * current; the mean of y if x does not vary."""
    y_mean = float(y.mean())
    if float(x.max()) == float(x.min()):
        return y_mean
    x_dev = x - x.mean()
    slope = float((x_dev * (y - y_mean)).sum() / (x_dev ** 2).sum())
    return y_mean + slope * (current - float(x.mean()))
