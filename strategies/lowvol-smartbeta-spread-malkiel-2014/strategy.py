"""Low-volatility smart beta minus cap weighting (long SPLV, short SPY).

Paper: Malkiel, B. G. (2014), "Is Smart Beta Really Smart?", The Journal of
Portfolio Management 40(5). doi:10.3905/jpm.2014.40.5.127

Rules (meta.json "rules"):
1. The universe is SPLV (long leg) and SPY (short leg).
2. Rebalance on the last trading session of each month.
3. At each rebalance, set the weight of SPLV to +100% of NAV and the weight of
   SPY to -100% of NAV (equal dollar amounts, gross exposure 200%, net exposure
   zero).
4. There is no timing signal, volatility scaling or beta adjustment: the same
   target weights are restored every month, and positions drift with prices
   between rebalances.
5. If either ETF has no price on the decision date, hold no position in either.

Implementation notes
* "No price on the decision date" means a missing (NaN) close in the last row of
  ``prices``. Both weights are then set to zero, which closes any open position.
* The engine's forced initial decision, which is not a month-end, uses the same
  target weights.
* The rules need only the current close, so lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "SPLV"
SHORT_TICKER = "SPY"
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPLV", "SPY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if pd.isna(close[LONG_TICKER]) or pd.isna(close[SHORT_TICKER]):
            return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
        return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
