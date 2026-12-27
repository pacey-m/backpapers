"""Equal-weight smart beta versus the cap-weighted S&P 500.

Paper: Malkiel, B. G. (2014), "Is Smart Beta Really Smart?", The Journal of
Portfolio Management 40(5), 127. doi:10.3905/jpm.2014.40.5.127

Rules (meta.json "rules"):
1. Decide on the last trading session of each month.
2. Set the weight of RSP (equal-weighted S&P 500) to +100% of NAV.
3. Set the weight of SPY (cap-weighted S&P 500) to -100% of NAV, so the position
   is dollar neutral with gross exposure of 200%.
4. There is no timing signal: the same target weights are restored at every
   month-end. No beta or volatility adjustment is applied.

Implementation notes
* rebalance = "M" makes the engine call weights() on each month's last session.
  The engine's one forced initial decision, two sessions before OOS_START, gets
  the same target weights, so the spread is in place when reporting starts.
* The weights are exactly +1.0 and -1.0, so the target gross exposure is exactly
  2.0, the engine's limit. Holdings drift with prices between month-ends.
* No signal uses price history, so lookback is a single session. If either fund
  has no price on the decision date, nothing is held, so that neither leg is
  ever opened without the other.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "RSP"
SHORT_TICKER = "SPY"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["RSP", "SPY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if pd.isna(close[LONG_TICKER]) or pd.isna(close[SHORT_TICKER]):
            return {}
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
