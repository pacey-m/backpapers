"""June-to-December small-minus-large spread (valuation seasonality).

Paper: Chen, Z. and Jindra, J. (2010), "A Valuation Study of Stock Market
Seasonality and the Size Effect", The Journal of Portfolio Management 36(3),
78-92. doi:10.3905/jpm.2010.36.3.078

Rules (meta.json "rules"):
1. Decision dates are the last NYSE session of each month (monthly rebalance).
2. At the last session of June, July, August, September, October and November:
   target weights are SPY +1.0 and IWM -1.0 (gross exposure 2.0).
3. At the last session of December and of January to May: target weights are 0
   for both (flat, cash earns nothing).
4. The position opened at the June month-end is therefore held through the
   November month-end decision and closed at the December month-end decision.
   Trades execute at the next session's close, so the position is effectively
   held from about the start of July to the end of December.
5. No other signal, scaling or stop is used. Expected to be out of the market
   about half of the year.

Implementation notes
* The signal depends only on the calendar month of the decision date
  (ctx.date.month); prices are not used.
* The engine's one forced initial decision (two sessions before OOS_START, in
  late December) is not a month-end. The simplest reading is applied there too:
  the month of the decision date decides, so December means flat.
* Both target weights are re-sent at every month-end. This restores exactly
  +1.0 / -1.0 each month and so keeps gross exposure at 2.0, the cap.
* lookback is minimal because no price history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "SPY"
SHORT_TICKER = "IWM"
LEG_WEIGHT = 1.0
ACTIVE_MONTHS = {6, 7, 8, 9, 10, 11}


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if int(ctx.date.month) in ACTIVE_MONTHS:
            return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
        return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
