"""External financing effect: share repurchasers minus new issuers (ETF proxy).

Paper: Bradshaw, M. T., Richardson, S. A. and Sloan, R. G. (2006), "The relation
between corporate financing activities, analysts' forecasts and stock returns",
Journal of Accounting and Economics. doi:10.1016/j.jacceco.2006.03.004

Rules (meta.json "rules"):
1. Instruments: PKW (stands for firms with strongly negative net external
   financing) and IPO (stands for firms with strongly positive net external
   financing).
2. On the last session of each month, set the weight of PKW to +0.5 (50% of NAV
   long) and the weight of IPO to -0.5 (50% of NAV short).
3. There is no timing signal and no filter: the dollar-neutral spread is always
   held and is reset to these weights every month.
4. Both ETFs must have a price on the decision date; otherwise hold no position
   in either.
5. The remaining capital stays in cash.

Implementation notes
* The weights are constant, so only the decision date's row is needed
  (lookback = 1).
* The engine's one forced initial decision is not a month-end. It gets the same
  target weights, so the spread is held from the start of the backtest.
* "Has a price" means a finite, positive close in the decision date's row. If
  either is missing, both weights are zero.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "PKW"
SHORT_TICKER = "IPO"
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["PKW", "IPO"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        for ticker in self.universe:
            price = float(close[ticker])
            if not math.isfinite(price) or price <= 0.0:
                return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
        return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
