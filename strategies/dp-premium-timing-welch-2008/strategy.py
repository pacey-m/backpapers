"""Dividend-price ratio timing of the equity premium.

Paper: Welch, I. and Goyal, A. (2008), "A Comprehensive Look at The Empirical
Performance of Equity Premium Prediction", Review of Financial Studies 21(4),
1455-1508. doi:10.1093/rfs/hhm014

Rules (meta.json "rules"):
1. Use only sessions on which both ^GSPC (price index, P) and ^SP500TR
   (total-return index, TR) have a close. Forward-fill ^IRX (13-week T-bill
   yield, in percent a year) onto those sessions.
2. Decide at the last session of each month. Month-end values are the values on
   the last session of each calendar month in the available history (at most
   about 700 sessions), including the decision date.
3. For each session s after the first, infer the dividend paid in index points:
   div_s = P_{s-1} * (TR_s / TR_{s-1} - P_s / P_{s-1}). Keep small negative
   values from rounding.
4. For each month-end m that has a month-end 12 months earlier in the history,
   let D12_m be the sum of div_s over all sessions after month-end m-12 up to and
   including month-end m. The predictor is x_m = ln(D12_m) - ln(P_m). Skip a
   month if D12_m is not positive.
5. The monthly excess return is
   y_m = ln(TR_m / TR_{m-1}) - ln(1 + IRX_{m-1} / 100 / 12), where IRX_{m-1} is
   the T-bill yield at the previous month-end.
6. Form all pairs (x_{m-1}, y_m) for which x_{m-1} exists and m is no later than
   the decision month. Fit y_m = a + b * x_{m-1} by ordinary least squares on
   these pairs (typically about 20).
7. The forecast for next month is a + b * x_T, where x_T is the predictor at the
   decision date. The historical mean is the average of the y_m in the same
   regression pairs.
8. If the forecast is above the historical mean, set SPY to +100% of NAV. If it
   is below, set SPY to -100%. If they are equal, or there are fewer than 18
   pairs, or x cannot be computed, hold cash.
9. ^GSPC, ^SP500TR and ^IRX always have zero weight. No truncation of forecasts
   and no sign restriction on b is applied.

Implementation notes
* lookback = 700 sessions.
* The first month in the window may be partial; its last session is still a
  month-end. "12 months earlier" is 12 positions back in the monthly series.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end; there the latest close stands in for the current month-end.
* If the decision month has no session with both index closes, x_T cannot be
  computed and the strategy holds cash.
* Pairs with a missing x or y (for example no ^IRX yet) are dropped.
* OLS is in closed form; if x has zero variance, hold cash.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

DIVIDEND_MONTHS = 12
MIN_PAIRS = 18
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^GSPC", "^SP500TR", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {"SPY": 0.0}

        index_closes = prices[["^GSPC", "^SP500TR"]].dropna()
        if index_closes.empty or index_closes.index[-1].to_period("M") != ctx.date.to_period("M"):
            return cash

        price = index_closes["^GSPC"]
        total = index_closes["^SP500TR"]
        tbill = prices["^IRX"].ffill().reindex(index_closes.index)

        dividends = price.shift(1) * (total / total.shift(1) - price / price.shift(1))

        month = index_closes.index.to_period("M")
        month_price = price.groupby(month).last()
        month_total = total.groupby(month).last()
        month_tbill = tbill.groupby(month).last()

        # Difference of running sums: dividends after month-end m-12 through month-end m.
        running = dividends.groupby(month).sum().cumsum()
        d12 = running - running.shift(DIVIDEND_MONTHS)
        x = np.log(d12.where(d12 > 0.0)) - np.log(month_price)

        y = np.log(month_total / month_total.shift(1)) - np.log(1.0 + month_tbill.shift(1) / 100.0 / 12.0)

        pairs = pd.DataFrame({"x": x.shift(1), "y": y}).dropna()
        x_now = float(x.iloc[-1])
        if len(pairs) < MIN_PAIRS or not np.isfinite(x_now):
            return cash

        x_mean = float(pairs["x"].mean())
        y_mean = float(pairs["y"].mean())
        x_dev = pairs["x"] - x_mean
        x_ss = float((x_dev ** 2).sum())
        if x_ss <= 0.0:
            return cash

        slope = float((x_dev * (pairs["y"] - y_mean)).sum()) / x_ss
        intercept = y_mean - slope * x_mean
        forecast = intercept + slope * x_now

        if forecast > y_mean:
            return {"SPY": LONG_WEIGHT}
        if forecast < y_mean:
            return {"SPY": SHORT_WEIGHT}
        return cash
