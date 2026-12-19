"""Variance risk premium timing of the S&P 500.

Paper: Bollerslev, T., Marrone, J., Xu, L. and Zhou, H. (2014), "Stock Return
Predictability and Variance Risk Premia: Statistical Inference and
International Evidence", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109014000453

Rules (meta.json "rules"):
1. Decision on the last session of each month, using SPY and ^VIX daily closes
   up to and including that day.
2. Implied variance IV = (VIX close / 100)^2, an annualised variance.
3. Realized variance RV = 252 times the mean of squared SPY daily log returns
   over the last 21 sessions. This is a trailing proxy for the variance
   expected over the next month.
4. VRP = IV - RV, computed for every session in the available history.
5. Compute the median of the daily VRP series over the last 500 sessions,
   including today. If fewer than 250 sessions are available, hold cash.
6. If today's VRP is greater than that median, set SPY weight to 1.0.
   Otherwise set SPY weight to 0 (cash, no interest). ^VIX weight is always 0.
7. Hold the position until the next month-end. The strategy is expected to be
   out of the market roughly 40-50% of the time.

Implementation notes
* SPY and ^VIX are aligned by date; rows where either close is missing are
  dropped before any computation.
* The first RV needs 22 closes (21 log returns), so lookback = 521 rows gives
  exactly 500 VRP observations for the median window.
* "Sessions available" in rule 5 is read as the number of valid VRP values in
  the window (at most 500). Fewer than 250 means cash.
* If today's VRP cannot be computed (the decision date was dropped for a
  missing close), the strategy holds cash (simplest reading).
* The engine's one forced initial decision is not a month-end; the same rule is
  applied there with the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RV_WINDOW = 21
MEDIAN_WINDOW = 500
MIN_OBS = 250
ANNUAL = 252.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "M"
    lookback = RV_WINDOW + MEDIAN_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {"SPY": 0.0, "^VIX": 0.0}
        data = prices[["SPY", "^VIX"]].dropna()
        if data.empty or data.index[-1] != prices.index[-1]:
            return cash

        log_ret = np.log(data["SPY"]).diff()
        rv = ANNUAL * (log_ret ** 2).rolling(RV_WINDOW).mean()
        iv = (data["^VIX"] / 100.0) ** 2
        vrp = (iv - rv).replace([np.inf, -np.inf], np.nan).dropna()

        if vrp.empty or vrp.index[-1] != data.index[-1]:
            return cash
        window = vrp.iloc[-MEDIAN_WINDOW:]
        if len(window) < MIN_OBS:
            return cash

        median = float(window.median())
        today = float(window.iloc[-1])
        return {"SPY": 1.0 if today > median else 0.0, "^VIX": 0.0}
