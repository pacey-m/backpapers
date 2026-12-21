"""Variance premium timing of the S&P 500.

Paper: Drechsler, I. and Yaron, A. (2010), "What's Vol Got to Do with It",
Review of Financial Studies. doi:10.1093/rfs/hhq085

Rules (meta.json "rules"):
1. Decide at the last session of each week. Trades fill at the next session's
   close.
2. Compute VIX variance = (VIX close / 100)^2, using the ^VIX close on the
   decision date.
3. Compute expected realized variance as a proxy: the sum of squared SPY daily
   log returns over the last 21 sessions, multiplied by 252/21 to annualize.
4. Variance premium VP = VIX variance - expected realized variance. Compute
   this series for each of the last 500 sessions, using the same trailing
   21-session realized variance at each date.
5. Signal: if today's VP is above the median of the VP values over the last
   500 sessions (including today), hold 100% SPY. Otherwise hold 0% (cash,
   which earns nothing).
6. The ^VIX weight is always 0.
7. Expect to be out of the market roughly half of the time, since the
   threshold is a trailing median.

Implementation notes
* SPY and ^VIX are aligned on common dates (rows with a NaN in either are
  dropped). Log returns are taken between consecutive remaining rows.
* 500 VP values each need 21 returns, so 521 aligned closes are required.
  With fewer (or any NaN in the 500 VP values) the strategy holds cash.
* "Above the median" is a strict inequality; a tie means cash.
* lookback = 540 sessions leaves a small margin over the 521 needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RV_WINDOW = 21
VP_WINDOW = 500
ANNUALIZE = 252.0
MIN_ROWS = VP_WINDOW + RV_WINDOW


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "W"
    lookback = 540

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {"SPY": 0.0, "^VIX": 0.0}
        data = prices[["SPY", "^VIX"]].dropna()
        if len(data) < MIN_ROWS:
            return cash

        log_ret = np.log(data["SPY"] / data["SPY"].shift(1))
        realised_var = (
            (log_ret ** 2).rolling(RV_WINDOW, min_periods=RV_WINDOW).sum()
            * ANNUALIZE / RV_WINDOW
        )
        vix_var = (data["^VIX"] / 100.0) ** 2
        vp = (vix_var - realised_var).iloc[-VP_WINDOW:]
        if len(vp) < VP_WINDOW or vp.isna().any():
            return cash

        today = float(vp.iloc[-1])
        median = float(vp.median())
        if not (np.isfinite(today) and np.isfinite(median)):
            return cash
        return {"SPY": 1.0 if today > median else 0.0, "^VIX": 0.0}
