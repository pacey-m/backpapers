"""Absolute momentum timing of individual stocks (S&P 500 members).

Paper: Venkataramani, R. and Kayal, P. (2021), "Systematic investment plans vs
market-timed investments", Macroeconomics and Finance in Emerging Market
Economies. doi:10.1080/17520843.2021.1969086

Rules (meta.json "rules"):
1. Decision date: last session of each month. Universe: the S&P 500 members on
   that date.
2. For each member compute the total return over the last 252 sessions (close
   today divided by close 252 sessions ago, minus 1). Skip stocks with
   insufficient history.
3. A stock qualifies if that return is greater than 0.
4. Each qualifying stock gets a weight of 1/N, where N is the number of members
   with valid data on that date. Non-qualifying stocks get 0. No shorts, no
   leverage.
5. The remaining weight (non-qualifying slices) stays in cash earning nothing.
   Hold until the next month-end.
6. The strategy is expected to be partly in cash, typically 20-40% of the time
   and more in bear markets.

Implementation notes
* lookback = 253 rows: today's close and the close 252 sessions earlier.
* "Valid data" means a finite, positive close both today and 252 sessions ago.
  N counts those members; stocks without them are skipped and do not count.
* If the window has fewer than 253 rows or no member has valid data, the
  strategy holds nothing (all cash).
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close.
* Gross exposure is (qualifiers / N) <= 1, so there is never leverage.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_SESSIONS = 252


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = MOM_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MOM_SESSIONS + 1:
            return {}
        now = prices.iloc[-1]
        then = prices.iloc[-(MOM_SESSIONS + 1)]
        valid = (
            np.isfinite(now) & np.isfinite(then) & (now > 0.0) & (then > 0.0)
        )
        n = int(valid.sum())
        if n == 0:
            return {}
        ret = now[valid] / then[valid] - 1.0
        qualifiers = sorted(ret.index[ret > 0.0])
        slice_w = 1.0 / n
        return {str(t): float(slice_w) for t in qualifiers}
