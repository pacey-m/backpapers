"""Market liquidity timing via a credit-liquidity proxy (HYG/IEF).

Paper: Cao, C., Chen, Y. J., Liang, B. and Lo, A. W. (2013), "Can hedge funds
time market liquidity?", Journal of Financial Economics.
doi:10.1016/j.jfineco.2013.03.009

Rules (meta.json "rules"):
1. At each month-end session, compute L = ln(HYG adjusted close / IEF adjusted
   close) for each of the last 7 month-ends (including the current one).
2. Liquidity is 'good' if the current L is above the simple average of the L
   values at the previous 6 month-ends, and 'poor' otherwise.
3. If liquidity is good, set weight SPY = +1.0 and IEF = 0.
4. If liquidity is poor, set weight SPY = 0 and IEF = +1.0.
5. HYG always has weight 0 (signal only).
6. Expected to be in IEF (out of equities) roughly 30-40% of the time.
7. Trades execute at the next session's close; no leverage and no shorts.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is the last row, so it is the "current month-end". The
  engine's one forced initial decision (two sessions before OOS_START) is not a
  month-end; there the latest close stands in for the current month-end.
* Ties (current L equal to the 6-month average) count as poor liquidity.
* If fewer than 7 month-ends are available, or any needed price is missing or
  non-positive, the strategy holds nothing (all cash).
* Rule 6 is a descriptive expectation, not a rule to implement.
* Execution at the next session's close is handled by the engine.
* lookback = 200 sessions (about 9.5 months) always contains at least 7 month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_MONTH_ENDS = 7  # current month-end plus the 6 before it


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "HYG"]
    rebalance = "M"
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices[["HYG", "IEF"]].groupby(prices.index.to_period("M")).last()
        if len(month_end) < N_MONTH_ENDS:
            return {}
        recent = month_end.iloc[-N_MONTH_ENDS:]
        hyg = recent["HYG"].to_numpy(dtype=float)
        ief = recent["IEF"].to_numpy(dtype=float)
        if not (np.all(np.isfinite(hyg)) and np.all(np.isfinite(ief))
                and np.all(hyg > 0) and np.all(ief > 0)):
            return {}
        level = np.log(hyg / ief)
        current = level[-1]
        previous_avg = level[:-1].mean()
        if current > previous_avg:
            return {"SPY": 1.0, "IEF": 0.0, "HYG": 0.0}
        return {"SPY": 0.0, "IEF": 1.0, "HYG": 0.0}
