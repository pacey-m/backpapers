"""Dollar-trend conditioned EM-minus-US equity spread.

Paper: Bruno, V. G. and Shin, H. S. (2019), "Currency Depreciation and Emerging
Market Corporate Distress", Management Science. doi:10.1287/mnsc.2018.3280

Rules (meta.json "rules"):
1. At each month-end, compute UUP's total return over the last 63 sessions
   using adjusted closes.
2. If that return is greater than 0 (dollar strength): target weights are
   EEM = -0.5 and SPY = +0.5.
3. If that return is 0 or negative (dollar weakness): target weights are
   EEM = +0.5 and SPY = -0.5.
4. UUP always has weight 0. Gross exposure is 1.0, the position is
   dollar-neutral, and there is no cash return.
5. The rule is always in the market with a long-short spread, so it is not a
   long-only timing rule.

Implementation notes
* UUP return = close[t] / close[t-63] - 1, where close[t] is the decision
  date's adjusted close (the last row), so 64 rows are needed.
* If there is not enough history or the UUP price is missing or non-positive,
  no positions are held (empty dict), as the extraction notes ask.
* The engine's forced first decision (not a month-end) uses the latest close in
  place of the month-end close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 63
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["EEM", "SPY", "UUP"]
    rebalance = "M"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        uup = prices["UUP"]
        if len(uup) < LOOKBACK_SESSIONS + 1:
            return {}
        now = float(uup.iloc[-1])
        then = float(uup.iloc[-1 - LOOKBACK_SESSIONS])
        if not (math.isfinite(now) and math.isfinite(then)) or then <= 0.0:
            return {}
        dollar_return = now / then - 1.0
        if dollar_return > 0.0:
            return {"EEM": -LEG, "SPY": LEG, "UUP": 0.0}
        return {"EEM": LEG, "SPY": -LEG, "UUP": 0.0}
