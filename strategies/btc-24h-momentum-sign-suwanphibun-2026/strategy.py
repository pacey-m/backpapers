"""Bitcoin prior-day return sign rule.

Paper: Suwanphibun, W., Prakash, S. and Soo, X. Y. (2026), "What Can Machine
Learning Learn About Bitcoin's Next-Day Direction?", arXiv:2612.18797.

Rules (meta.json "rules"):
1. Each UTC day, at the 24:00 UTC close, compute r = close_t / close_{t-1} - 1
   for BTC-USD, i.e. the last 24-hour return.
2. If r > 0, set the target weight to +1.0 in BTC-USD for the next day.
   Otherwise set the weight to 0 (cash, no interest).
3. No shorting and no leverage. Rebalance daily, with execution at the next
   session's close per the engine.

Implementation notes
* Crypto runs on the 24/7 UTC calendar, so each row of ``prices`` is one UTC
  day's close and the decision on day t uses close_t (the last row) and
  close_{t-1} (the row before it).
* If there is no prior close, or either close is missing, non-positive or not
  finite, the strategy holds cash (weight 0).
* r exactly 0 means cash, as the rule says ("otherwise").
* The target is returned every day as the rule prescribes. While long, a 100%
  BTC position stays at 100% as the price moves, so a repeated 1.0 target
  trades nothing.
* lookback = 5 days. Only the last two closes are used; the extra rows are a
  margin.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKER]
        if len(closes) < 2:
            return {TICKER: 0.0}
        prev = float(closes.iloc[-2])
        last = float(closes.iloc[-1])
        if not (math.isfinite(prev) and math.isfinite(last)) or prev <= 0.0:
            return {TICKER: 0.0}
        r = last / prev - 1.0
        return {TICKER: LONG_WEIGHT if r > 0.0 else 0.0}
