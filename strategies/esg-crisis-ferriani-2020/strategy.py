"""Low-ESG-risk equities against the market in high-uncertainty periods.

Paper: Ferriani, F. and Natoli, F. (2020), "ESG risks in times of Covid-19",
Applied Economics Letters. doi:10.1080/13504851.2020.1830932

The paper studies fund flows and describes no trading strategy. The rules below
are the extension of its finding given in meta.json.

Rules (meta.json "rules"):
1. Decide on the last session of each week, using that day's closing level of
   the VIX index (^VIX).
2. If the VIX close is strictly above 25, set target weights of +0.50 in SUSA,
   +0.50 in DSI and -1.00 in SPY (gross exposure 2, roughly dollar-neutral).
3. If the VIX close is 25 or lower, set all weights to zero and stay in cash.
4. ^VIX is a signal only and always has a weight of zero.
5. The position is expected to be off most of the time and on only during
   stress episodes.

Implementation notes
* The VIX level is the latest available ^VIX close on or before the decision
  date. If the window holds no VIX value at all, all weights are zero.
* The full target weights are returned on every call, zeros included, so an
  open position is reset to its targets each week while the signal is on.
* Rule 5 describes expected behaviour and adds no condition to the code.
* The engine's one forced initial decision need not be a week-end; it applies
  the same test to the latest close.
* lookback = 10 sessions, enough to carry a VIX close over a short data gap.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^VIX"
VIX_THRESHOLD = 25.0
ON_WEIGHTS = {"SUSA": 0.50, "DSI": 0.50, "SPY": -1.00}


class Strategy(BaseStrategy):
    universe = ["SUSA", "DSI", "SPY", "^VIX"]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        vix = prices[SIGNAL].dropna()
        if not vix.empty and float(vix.iloc[-1]) > VIX_THRESHOLD:
            target.update(ON_WEIGHTS)
        return target
