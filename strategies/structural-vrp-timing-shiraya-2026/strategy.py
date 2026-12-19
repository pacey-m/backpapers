"""Variance risk premium proxy timing of the S&P 500.

Paper: Shiraya, K., Yamakami, T. and Yamazaki, A. (2026), "Forecasting Realized
Volatility from Option Prices: A Structural Approach", Review of Finance.
doi:10.1093/rof/rfag061

Rules (meta.json "rules"):
1. Decide on the last session of each week, using data up to and including that day.
2. Compute the implied variance IV = (VIX close / 100)^2.
3. Compute the realized variance RV = 252 times the mean of squared SPY daily log
   returns over the last 21 sessions.
4. The proxy is VRP = IV - RV, computed for every session in the last 504
   sessions of history.
5. Compute the percentile rank of today's VRP within the last 504 daily VRP
   values, today's included.
6. If the percentile rank is at least 0.5, hold SPY at weight +1.0. Otherwise
   hold cash (SPY weight 0).
7. The ^VIX weight is always 0, and there are no short positions.
8. No position is taken until 504 sessions of history are available.
9. The strategy is expected to be in cash about 40-50% of the time, since a
   median threshold is used.

Implementation notes
* SPY and ^VIX are aligned by date; rows where either is missing are dropped.
* The first VRP value needs 22 SPY closes (21 log returns), so 504 VRP values
  need 525 rows; lookback = 530 leaves a small margin.
* Percentile rank (ambiguous in the rules) is read as the fraction of the 504
  VRP values that are less than or equal to today's VRP (today counts, so the
  rank lies in (0, 1]).
* With fewer than 504 VRP values the strategy holds cash.
* On each weekly decision SPY is set to exactly 1.0 or 0.0, as the rule states.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RV_WINDOW = 21
RANK_WINDOW = 504
THRESHOLD = 0.5
ANNUAL = 252.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "W"
    lookback = 530

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"SPY": 0.0, "^VIX": 0.0}
        df = prices[["SPY", "^VIX"]].dropna()
        df = df[(df["SPY"] > 0) & (df["^VIX"] > 0)]
        log_ret = np.log(df["SPY"]).diff()
        rv = ANNUAL * (log_ret ** 2).rolling(RV_WINDOW).mean()
        iv = (df["^VIX"] / 100.0) ** 2
        vrp = (iv - rv).dropna()
        if len(vrp) < RANK_WINDOW:
            return flat
        window = vrp.iloc[-RANK_WINDOW:]
        today = float(window.iloc[-1])
        if not np.isfinite(today):
            return flat
        pct_rank = float((window <= today).mean())
        if pct_rank >= THRESHOLD:
            return {"SPY": 1.0, "^VIX": 0.0}
        return flat
