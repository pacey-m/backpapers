"""India size factor (small minus large) ETF spread.

Paper: Taneja, Y. P. (2010), "Revisiting Fama French Three-Factor Model in
Indian Stock Market", Vision: The Journal of Business Perspective 14(4).
doi:10.1177/097226291001400403

Rules (meta.json "rules"):
1. Instruments: SMIN (India small caps) and INDA (broad India, large-cap
   dominated).
2. At each month-end close, set the target weights to +0.5 SMIN and -0.5 INDA
   (dollar-neutral, gross exposure 1.0).
3. Hold until the next month-end, then rebalance to the same weights; trades
   execute at the next session's close.
4. Remaining capital is held in cash earning nothing.
5. There is no timing signal: the position is always on.

Implementation notes
* rebalance = "M", so the engine calls ``weights`` on each month-end (plus its
  one forced initial decision). Each call returns the same constant +0.5/-0.5
  target, which resets the drifted spread back to equal dollar weights.
* The engine handles execution at the next session's close and the cash
  accounting.
* Following the extraction notes, if either ETF has no price on the decision
  date, nothing is traded on that date (return None). The engine normally
  guarantees prices, so this is a safeguard only.
* The rules use no price history, so lookback is small (5 sessions).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "SMIN"
SHORT_TICKER = "INDA"
LONG_WEIGHT = 0.5
SHORT_WEIGHT = -0.5


class Strategy(BaseStrategy):
    universe = ["SMIN", "INDA"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        last = prices.iloc[-1]
        for t in (LONG_TICKER, SHORT_TICKER):
            value = last.get(t)
            if value is None or not math.isfinite(float(value)):
                return None
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
