"""Variance risk premium timing of the S&P 500.

Paper: Chabi-Yo, F., Du, J., Liu, Y. and Zhang, Z. (2026), "Timing versus
Hedging: Conditioning Information in Entropy Bounds", SSRN working paper.
doi:10.2139/ssrn.7798319

Rules (meta.json "rules"):
1. At each month-end session t, compute implied variance
   IV = (VIX close / 100)^2 / 12, the monthly variance implied by the VIX.
2. Compute realized variance RV as the sum of squared SPY daily log returns
   over the last 21 sessions.
3. Define VRP_t = IV_t - RV_t.
4. Compute the same VRP series at every session over the last 252 sessions
   (using each day's VIX and its own trailing 21-session RV), and take its
   median over that window.
5. If VRP_t is above that median, set the SPY weight to 1.0; otherwise set it
   to 0 (cash, no interest). The VIX weight is always 0.
6. Rebalance at each month-end. Expect to be out of the market roughly 40-50%
   of the time.
7. Skip decisions until at least 273 sessions of history are available.

Implementation notes
* SPY and ^VIX are aligned on common dates (rows where either is missing are
  dropped, an inner join).
* The median uses the last 252 daily VRP values, today's included. Each VRP
  value needs 21 log returns (22 closes), so 252 values need 273 aligned rows.
* "Skip decisions" is read as "no change": with fewer than 273 aligned rows the
  strategy returns None. lookback = 300 leaves a margin, so in practice every
  decision has enough history.
* "Above" is strict: VRP_t equal to the median means cash.
* The engine's forced first decision (not a month-end) applies the same rule
  using the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RV_WINDOW = 21
MEDIAN_WINDOW = 252
MIN_HISTORY = 273
MONTHS_PER_YEAR = 12.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        data = prices[["SPY", "^VIX"]].dropna(how="any")
        if len(data) < MIN_HISTORY:
            return None

        log_ret = np.log(data["SPY"]).diff()
        rv = (log_ret ** 2).rolling(RV_WINDOW).sum()
        iv = (data["^VIX"] / 100.0) ** 2 / MONTHS_PER_YEAR
        vrp = (iv - rv).dropna()
        if len(vrp) < MEDIAN_WINDOW:
            return None

        window = vrp.iloc[-MEDIAN_WINDOW:]
        today = float(window.iloc[-1])
        median = float(window.median())
        if not (np.isfinite(today) and np.isfinite(median)):
            return {"SPY": 0.0, "^VIX": 0.0}

        spy_weight = 1.0 if today > median else 0.0
        return {"SPY": spy_weight, "^VIX": 0.0}
