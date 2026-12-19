"""Value minus growth ETF spread (HML proxy).

Paper: Karki, D. and Ghimire, B. (2016), "Explaining Stock Returns in Nepal:
Application of Single and Multi-factor models", Journal of Finance and
Investment Analysis 5(3).

Rules (meta.json "rules"):
1. Universe: IWD (long leg) and IWF (short leg).
2. At each month-end session, set the target weight of IWD to +0.5 and of
   IWF to -0.5.
3. No signal or filter is used: the spread is held continuously and
   rebalanced to these weights monthly.
4. Gross exposure is 1.0 and net exposure is 0; no cash is used beyond that.

Implementation notes
* rebalance = "M": the engine calls weights at each month-end session (plus
  one forced initial decision, which is not a month-end), and the same fixed
  targets are returned every time, so holdings are reset to +0.5/-0.5 monthly
  and drift with prices in between.
* No price signal is used; lookback is kept minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "IWD"
SHORT_TICKER = "IWF"
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
