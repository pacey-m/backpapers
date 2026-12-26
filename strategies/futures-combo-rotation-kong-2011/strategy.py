"""Cross-asset futures rotation on combined lagged-return forecasts.

Paper: Kong, A., Rapach, D. E., Strauss, J. and Zhou, G. (2011), "Predicting
Market Components Out of Sample: Asset Allocation Implications", The Journal of
Portfolio Management 37(4). doi:10.3905/jpm.2011.37.4.029
(This applies the paper's forecast-combination idea to eight futures.)

Rules (meta.json "rules"):
1. The universe is eight futures: ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, 6E=F and
   6J=F.
2. Decide on the last session of each month. For each market, take the last
   close of every calendar month in the price history available on that date
   (the decision date is the current month's close) and compute simple monthly
   returns from consecutive month-end closes.
3. Use the most recent 32 monthly returns, or all of them if fewer are
   available. These give up to 31 pairs of (predictor in month s, target in
   month s+1).
4. For each target market i and each of the eight predictor markets j
   (including i itself), estimate by ordinary least squares with an intercept:
   r_i(s+1) = a + b * r_j(s), using all pairs in the window.
5. Each of these regressions gives a forecast a + b * r_j(t), where r_j(t) is
   market j's return in the month just ended.
6. The combined forecast for market i is the simple average of its eight
   one-variable forecasts.
7. Rank the eight markets by combined forecast. Go long the three highest with
   a weight of +1/3 each and short the three lowest with a weight of -1/3 each.
   The two middle markets get zero weight.
8. Gross exposure is therefore 200% of NAV (100% long, 100% short). Hold the
   weights until the next month-end.
9. If fewer than 24 regression pairs are available for the eight markets, hold
   no positions.

Implementation notes
* A month-end close is the last non-missing close of each calendar month in the
  window. A partial first month still supplies a valid month-end close. On the
  engine's one forced initial decision (not a month-end), the latest close
  stands in for the current month-end.
* lookback = 700 sessions is enough for the 33 month-end closes behind 32
  monthly returns.
* All regressions use the same aligned pairs: a pair is dropped if any market
  lacks a return in month s or s+1. If any market lacks the latest return, no
  forecast is possible and nothing is held.
* A predictor with zero variance gets b = 0, so its forecast is the target mean.
* Ranking ties are broken by the order of the instrument list (stable sort).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_MONTHS = 32
MIN_PAIRS = 24
NUM_LONG = 3
NUM_SHORT = 3
POSITION = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "CL=F", "GC=F", "HG=F", "ZC=F", "6E=F", "6J=F"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe]
        month_end = closes.groupby(closes.index.to_period("M")).last()
        monthly = (month_end / month_end.shift(1) - 1.0).iloc[1:]
        returns = monthly.iloc[-RETURN_MONTHS:].to_numpy(dtype=float)

        # Aligned pairs: predictors in month s, targets in month s+1.
        x = returns[:-1]
        y = returns[1:]
        valid = np.isfinite(x).all(axis=1) & np.isfinite(y).all(axis=1)
        if int(valid.sum()) < MIN_PAIRS:
            return {}
        latest = returns[-1]
        if not np.isfinite(latest).all():
            return {}
        x = x[valid]
        y = y[valid]

        x_mean = x.mean(axis=0)
        y_mean = y.mean(axis=0)
        x_dev = x - x_mean
        y_dev = y - y_mean
        sxx = (x_dev ** 2).sum(axis=0)
        sxy = x_dev.T @ y_dev  # rows: predictor j, columns: target i

        # slopes[j, i] is b in r_i(s+1) = a + b * r_j(s); a = mean_i - b * mean_j.
        slopes = np.divide(
            sxy, sxx[:, None], out=np.zeros_like(sxy), where=sxx[:, None] > 0.0
        )
        forecasts = y_mean[None, :] + slopes * (latest - x_mean)[:, None]
        combined = forecasts.mean(axis=0)

        order = np.argsort(-combined, kind="stable")
        target = {ticker: 0.0 for ticker in self.universe}
        for i in order[:NUM_LONG]:
            target[self.universe[int(i)]] = POSITION
        for i in order[-NUM_SHORT:]:
            target[self.universe[int(i)]] = -POSITION
        return target
