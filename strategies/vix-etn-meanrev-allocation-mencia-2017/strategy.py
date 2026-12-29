"""VIX ETN allocation from a mean-reverting VIX signal.

Paper: Mencía, J. and Sentana, E. (2017), "Volatility-Related Exchange Traded
Assets: An Econometric Investigation", Journal of Business and Economic
Statistics. doi:10.1080/07350015.2016.1216852

Rules (meta.json "rules"):
1. Decide on the last session of each week using adjusted daily closes.
2. Compute s = ln(VIX close today) minus the mean of ln(VIX close) over the
   previous 500 sessions (use at least 250 if fewer are available).
3. If s > 0.15 (VIX clearly above its long-run mean, with expected reversion
   down): target weight -0.40 in VIXY and +0.20 in VIXM.
4. Otherwise hold nothing (cash, no interest). The ^VIX weight is always 0.
5. Gross exposure is at most 0.60. The strategy is expected to be in cash
   roughly 60-70% of the time.
6. Trades execute at the next session's close under the engine's standard cost.

Implementation notes
* lookback = 501 rows: today's close plus the 500 previous sessions. The mean
  of ln(VIX) excludes today's close ("previous 500 sessions").
* Fewer than 250 valid previous VIX closes, a missing/non-positive VIX close
  today, or a missing VIXY/VIXM price today -> hold cash.
* Weights are re-sent every week (the rules set targets directly), so a held
  position is reset to -0.40 / +0.20 at each weekly decision.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
SHORT_ETF = "VIXY"
MID_ETF = "VIXM"
WINDOW = 500
MIN_WINDOW = 250
THRESHOLD = 0.15
SHORT_WEIGHT = -0.40
MID_WEIGHT = 0.20


class Strategy(BaseStrategy):
    universe = ["VIXY", "VIXM", "^VIX"]
    rebalance = "W"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {SHORT_ETF: 0.0, MID_ETF: 0.0, VIX: 0.0}
        last = prices.iloc[-1]
        vix_today = last[VIX]
        if not (np.isfinite(vix_today) and vix_today > 0.0):
            return flat
        if not (np.isfinite(last[SHORT_ETF]) and np.isfinite(last[MID_ETF])):
            return flat

        past = prices[VIX].iloc[:-1].iloc[-WINDOW:]
        past = past[(past > 0.0) & np.isfinite(past)]
        if len(past) < MIN_WINDOW:
            return flat

        s = float(np.log(vix_today)) - float(np.log(past).mean())
        if s > THRESHOLD:
            return {SHORT_ETF: SHORT_WEIGHT, MID_ETF: MID_WEIGHT, VIX: 0.0}
        return flat
