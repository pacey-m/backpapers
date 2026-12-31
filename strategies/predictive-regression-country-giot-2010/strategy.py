"""Relative T-bill yield forecasts applied to bonds, gold, commodities and the dollar.

Paper: Giot, P. and Petitjean, M. J. K. (2011), "On the statistical and economic
performance of stock return predictive regression models: an international
perspective", Quantitative Finance. doi:10.1080/14697680903468971
(The paper trades stock indices only; meta.json carries its rule to other assets.)

Rules (meta.json "rules"):
1. The portfolio has four equal slices of 25%, one each for TLT, GLD, DBC and
   UUP. Each slice is run separately with its own regression and holds either its
   ETF or BIL. Decisions are made at each month-end.
2. The short-term rate i(t) is the close of ^IRX (13-week T-bill yield, in
   percent) on the last session of month t. Month-end values are used for all
   prices and yields. Every month-end available in the price history up to the
   decision date is used.
3. The predictor z(t) is i(t) minus the simple average of the 12 preceding
   month-end values i(t-1) to i(t-12). No logarithm is taken.
4. For each ETF, y(t) = ln(P(t)/P(t-1)) - ln(1 + i(t-1)/1200), where P is the
   month-end adjusted close.
5. For each ETF, at each month-end R, fit by OLS y(s+1) = a + b*z(s) + g*y(s)
   over all months s for which z(s), y(s) and y(s+1) are known by R. Require at
   least 15 observations; with fewer, the slice holds BIL. The forecast is
   f = a + b*z(R) + g*y(R). No small-sample bias correction.
6. The expected sign of b is negative. If the estimate of b is positive, set b to
   zero, keeping a and g as estimated, before forecasting. A negative forecast is
   truncated to zero.
7. If f is strictly greater than zero, the slice holds 25% in its ETF, otherwise
   25% in BIL. No short positions and no leverage.

Implementation notes
* Month-end rows are the last available session of each calendar month in the
  window. ^IRX is forward-filled before sampling and always gets weight 0.
* The engine's forced initial decision is not a month-end; there the latest close
  stands in for the current month-end.
* lookback = 700 sessions (about 33 month-ends) gives about 20 observations per
  regression on a rolling window, not the paper's recursive sample.
* The regression is solved with numpy.linalg.lstsq, which copes with a nearly
  constant z in near-zero-rate periods. Months with missing values are dropped.
* A missing z(R) or y(R) means no forecast, so the slice holds BIL.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = ["TLT", "GLD", "DBC", "UUP"]
CASH = "BIL"
RATE = "^IRX"
SLICE = 0.25
AVERAGE_MONTHS = 12
MIN_OBSERVATIONS = 15


class Strategy(BaseStrategy):
    universe = ["TLT", "GLD", "DBC", "UUP", "BIL", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        filled = prices.assign(**{RATE: prices[RATE].ffill()})
        month_end = filled.groupby(filled.index.to_period("M")).last()

        rate = month_end[RATE]
        z = rate - rate.shift(1).rolling(AVERAGE_MONTHS).mean()
        bill_return = np.log1p(rate.shift(1) / 1200.0)

        target: dict[str, float] = {RATE: 0.0}
        cash_weight = 0.0
        for asset in ASSETS:
            y = np.log(month_end[asset]).diff() - bill_return
            if self._forecast(z, y) > 0.0:
                target[asset] = SLICE
            else:
                target[asset] = 0.0
                cash_weight += SLICE
        target[CASH] = cash_weight
        return target

    def _forecast(self, z: pd.Series, y: pd.Series) -> float:
        """Restricted one-month forecast of the excess return; 0 if unavailable."""
        sample = pd.DataFrame({"z": z, "y": y, "y_next": y.shift(-1)}).dropna()
        z_now = float(z.iloc[-1])
        y_now = float(y.iloc[-1])
        if len(sample) < MIN_OBSERVATIONS or not (np.isfinite(z_now) and np.isfinite(y_now)):
            return 0.0

        design = np.column_stack(
            [np.ones(len(sample)), sample["z"].to_numpy(), sample["y"].to_numpy()]
        )
        a, b, g = np.linalg.lstsq(design, sample["y_next"].to_numpy(), rcond=None)[0]
        b = min(float(b), 0.0)
        forecast = float(a) + b * z_now + float(g) * y_now
        return max(forecast, 0.0)
