"""Share issuance: net repurchasers minus the market.

Paper: Pontiff, J. and Woodgate, A. (2008), "Share Issuance and Cross-sectional
Returns", The Journal of Finance. doi:10.1111/j.1540-6261.2008.01335.x

Rules (meta.json "rules"):
1. Two instruments: PKW (stands for the low share issuance stocks) and VTI
   (stands for the average stock).
2. At the last session of each month, set the weight of PKW to +1.0 (100% of NAV
   long) and the weight of VTI to -1.0 (100% of NAV short).
3. There is no timing signal and no lookback: the stock selection on share
   issuance is made inside the ETF's index, which picks firms with a large net
   reduction in shares outstanding over the trailing year.
4. The position is dollar-neutral with gross exposure of 2. The monthly
   rebalance restores both legs to these weights. The rest of the capital stays
   in cash.

Implementation notes
* The same target weights are returned on every decision date, including the
  engine's forced initial decision (which is not a month-end), so both legs are
  reset to +1.0 and -1.0 each month.
* If either ETF has no price on the decision date, no position is held (from the
  extraction step's notes).
* lookback = 1: only the decision date's close is needed, to check that both
  prices exist.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "PKW"
SHORT_TICKER = "VTI"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["PKW", "VTI"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if pd.isna(close[LONG_TICKER]) or pd.isna(close[SHORT_TICKER]):
            return {}
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
