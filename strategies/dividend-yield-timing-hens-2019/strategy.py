"""Stock-bond timing by relative dividend yield.

Paper: Hens, T., Schenk-Hoppé, K. R. and Woesthoff, M.-H. (2019), "Escaping the
Backtesting Illusion", The Journal of Portfolio Management.
doi:10.3905/jpm.2019.1.123

Rules (meta.json "rules"):
1. Decide on the last NYSE session of each month t and hold the resulting weights
   until the next month-end decision, when the portfolio is rebalanced to the
   new targets.
2. Let q(t-1) be the average of all daily ^GSPC closes in the calendar month
   before month t, following Shiller's monthly average prices.
3. Let d(t) be the monthly S&P 500 dividend in index points. The dividend points
   of one day are the previous ^GSPC close times the difference between the daily
   return of ^SP500TR and the daily return of ^GSPC. Sum them over the 12
   calendar months ending with month t and divide by 12.
4. Let i(t-1) be the monthly bond yield of the previous month: average the daily
   ^TNX closes (annual yield in percent) over month t-1, divide by 100 to get y,
   and set i = (1+y)^(1/12) - 1.
5. Compute s = (d(t)/q(t-1) - i(t-1)) / (i(t-1) + d(t)/q(t-1)).
6. Stock weight lambda = arctan(a * s) / pi + 1/2 with a = 1.
7. Put a fraction lambda of NAV in SPY and the remaining 1 - lambda in IEF. No
   leverage and no short positions.

Implementation notes
* ^GSPC, ^SP500TR and ^TNX are signal inputs only and always get weight 0.
* ^GSPC and ^SP500TR are aligned on the dates where both have a value before
  daily returns are taken. Small negative dividend points from rounding are kept,
  as they net out in the 12-month sum.
* The 12 dividend months must all be complete: the data must reach back into the
  month before the first of them, so that its first day has a previous close.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end. There month t is taken as it stands to date.
* If an input is missing, or i + d/q is not positive, the positions are left
  unchanged (no position before the first valid signal).
* lookback = 300 sessions (about 14 months) covers the 12 dividend months and
  the close before them.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

DIVIDEND_MONTHS = 12
AGGRESSIVENESS = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "^GSPC", "^SP500TR", "^TNX"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month = ctx.date.to_period("M")
        previous = month - 1

        pair = prices[["^GSPC", "^SP500TR"]].dropna()
        if pair.empty or pair.index[0].to_period("M") > month - DIVIDEND_MONTHS:
            return None
        index = pair["^GSPC"]
        total = pair["^SP500TR"]
        points = (index.shift(1) * (total / total.shift(1) - index / index.shift(1))).dropna()
        monthly_points = points.groupby(points.index.to_period("M")).sum()
        window = monthly_points.reindex(
            pd.period_range(end=month, periods=DIVIDEND_MONTHS, freq="M")
        )
        if window.isna().any():
            return None
        dividend = float(window.sum()) / DIVIDEND_MONTHS

        last_month = prices.loc[prices.index.to_period("M") == previous]
        price = float(last_month["^GSPC"].mean())
        annual_yield = float(last_month["^TNX"].mean()) / 100.0
        if not (math.isfinite(price) and math.isfinite(annual_yield)) or price <= 0.0 or annual_yield <= -1.0:
            return None
        bond_yield = (1.0 + annual_yield) ** (1.0 / 12.0) - 1.0

        dividend_yield = dividend / price
        denominator = bond_yield + dividend_yield
        if not math.isfinite(denominator) or denominator <= 0.0:
            return None
        signal = (dividend_yield - bond_yield) / denominator
        stock_weight = math.atan(AGGRESSIVENESS * signal) / math.pi + 0.5

        return {
            "SPY": stock_weight,
            "IEF": 1.0 - stock_weight,
            "^GSPC": 0.0,
            "^SP500TR": 0.0,
            "^TNX": 0.0,
        }
