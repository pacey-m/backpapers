"""Mean-reversion equity premium timing (SPY).

Paper: Michaelides, A. and Zhang, Y. (2017), "Stock Market Mean Reversion and
Portfolio Choice Over the Life Cycle", Journal of Financial and Quantitative
Analysis. doi:10.1017/s0022109017000357

Rules (meta.json "rules"):
1. At each month-end, take SPY's last 500 daily adjusted closes up to and
   including that date.
2. Compute d = ln(P_today / mean of those 500 closes).
3. Target SPY weight = clip(0.5 - d / 0.30, 0, 1). Example: d=0 gives 0.5,
   d=-0.15 or lower gives 1.0, d=+0.15 or higher gives 0.
4. The rest of capital stays in cash, which earns nothing. No shorting or
   leverage.
5. Expected time out of the market: the weight falls below 0.25 only when SPY
   sits more than about 7.5% above its 2-year average, which is common in bull
   markets, so average exposure is roughly 0.4 to 0.6. (Descriptive; no code.)

Implementation notes
* lookback = 500 sessions, so ``prices`` holds exactly the 500 closes of rule 1
  (the decision date's close is the last row and is included in the mean).
* If fewer than 500 valid closes are available (or the data are unusable), the
  strategy holds no position, as instructed by the extraction notes.
* The weight uses the close on the decision date; the engine executes at the
  next session's close. The forced first decision (not a month-end) uses the
  same calculation on its latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
BASE_WEIGHT = 0.5
SLOPE = 0.30
MIN_WEIGHT = 0.0
MAX_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices["SPY"].iloc[-WINDOW:].dropna()
        if len(closes) < WINDOW:
            return {"SPY": 0.0}
        p_today = float(closes.iloc[-1])
        avg = float(closes.mean())
        if not (p_today > 0.0 and avg > 0.0) or not math.isfinite(p_today / avg):
            return {"SPY": 0.0}
        d = math.log(p_today / avg)
        w = min(max(BASE_WEIGHT - d / SLOPE, MIN_WEIGHT), MAX_WEIGHT)
        return {"SPY": float(w)}
