"""Equity premium timing with sign-restricted T-bill regressions.

Paper: Campbell, J. Y. and Thompson, S. B. (2008), "Predicting Excess Stock
Returns Out of Sample: Can Anything Beat the Historical Average?", Review of
Financial Studies 21(4), 1509-1531. doi:10.1093/rfs/hhm055

Rules (meta.json "rules"):
1. Decide on the last session of each month. SPY is the only traded instrument;
   ^IRX is never traded (weight 0).
2. Take month-end values as the last available close of each calendar month in
   the history up to and including the decision date, for SPY and ^IRX
   (forward-fill missing ^IRX values). Let y(s) be the ^IRX close at month-end s
   divided by 100.
3. For each month-end s that has a preceding month-end s-1, compute the monthly
   excess return r(s) = SPY(s) / SPY(s-1) - 1 - y(s-1) / 12, and pair it with
   the predictor x = y(s-1).
4. Use all such pairs available in the history window (at most about 33 months).
   If there are fewer than 24 pairs, hold 0% SPY.
5. Fit an ordinary least squares regression with intercept:
   r(s) = a + b * y(s-1).
6. Slope restriction: theory here says a higher bill rate predicts a lower
   excess return. If b is greater than or equal to zero, or the predictor has no
   variation, set the monthly forecast to the long-run average excess return,
   fixed at 0.005 (0.5% a month). Otherwise the forecast is a + b * y(t), where
   y(t) is the bill rate at the decision date.
7. Forecast restriction: if the forecast is negative, set it to zero.
8. Estimate the monthly return variance as the sample variance (ddof = 1) of the
   same excess returns r(s).
9. SPY weight = forecast / (3 * variance), where 3 is the risk aversion
   coefficient, limited to the range 0 to 1.5. Any capital not in SPY stays in
   cash; weights above 1 are borrowed.
10. The position is out of the market whenever the restricted forecast is zero.
    How often this happens was not estimated in advance; the paper does not
    report it.

Implementation notes
* lookback = 700 sessions (about 33 months) gives at most about 33 pairs.
* The first month-end in the window may come from a partial month; it is used as
  it is.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end value.
* Pairs with a missing value in either series are dropped. Zero or slightly
  negative bill yields are kept.
* The predictor counts as having no variation if its variance is below 1e-12.
* If the return variance is zero or undefined, SPY is held at 0%.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_PAIRS = 24
NO_VARIATION = 1e-12
LONG_RUN_PREMIUM = 0.005
RISK_AVERSION = 3.0
MAX_WEIGHT = 1.5


class Strategy(BaseStrategy):
    universe = ["SPY", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"SPY": 0.0, "^IRX": 0.0}

        months = prices.index.to_period("M")
        spy = prices["SPY"].groupby(months).last()
        bill = prices["^IRX"].ffill().groupby(months).last() / 100.0

        lagged_bill = bill.shift(1)
        excess = spy / spy.shift(1) - 1.0 - lagged_bill / 12.0
        pairs = pd.DataFrame({"r": excess, "x": lagged_bill}).dropna()
        if len(pairs) < MIN_PAIRS:
            return flat

        r = pairs["r"]
        x = pairs["x"]

        forecast = LONG_RUN_PREMIUM
        if float(x.var(ddof=1)) >= NO_VARIATION:
            x_dev = x - x.mean()
            slope = float((x_dev * (r - r.mean())).sum() / (x_dev ** 2).sum())
            if slope < 0.0:
                intercept = float(r.mean()) - slope * float(x.mean())
                forecast = intercept + slope * float(bill.iloc[-1])

        variance = float(r.var(ddof=1))
        if not math.isfinite(forecast) or not math.isfinite(variance) or variance <= 0.0:
            return flat

        forecast = max(forecast, 0.0)
        weight = min(max(forecast / (RISK_AVERSION * variance), 0.0), MAX_WEIGHT)
        return {"SPY": float(weight), "^IRX": 0.0}
