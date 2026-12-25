"""Global ESG premium: long broad market ETFs, short ESG equity ETFs.

Paper: Gregory, R. P., Stead, J. G. and Stead, E. (2020), "The global pricing of
environmental, social, and governance (ESG) criteria", Journal of Sustainable
Finance & Investment. doi:10.1080/20430795.2020.1731786

Rules (meta.json "rules"):
1. Rebalance at the last session of each month. No price-based signal or
   lookback is used: the target weights are the same every month.
2. US leg: long SPY with weight +0.50; short DSI with weight -0.25 and short
   SUSA with weight -0.25.
3. Developed ex-US leg: long EFA with weight +0.25; short ESGD with weight -0.25.
4. Emerging markets leg: long EEM with weight +0.25; short ESGE with weight -0.25.
5. The portfolio is dollar-neutral within each region, with a total gross
   exposure of 2.0. No volatility or beta scaling is applied.
6. If any of the seven ETFs has no price on the decision date, set both sides of
   that ETF's regional leg to zero and leave the other legs unchanged.

Implementation notes
* "No price" means a missing (NaN) close in the decision date's row.
* "Leave the other legs unchanged" is read as: the other legs keep their usual
  target weights (they are not rescaled to make up for the closed leg).
* The engine's one forced initial decision, which is not a month-end, gets the
  same constant target weights.
* lookback = 1 because only the decision date's row is needed.
* All weights are exact binary fractions, so gross exposure is exactly 2.0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

# One mapping of target weights per region.
LEGS = (
    {"SPY": 0.50, "DSI": -0.25, "SUSA": -0.25},  # US
    {"EFA": 0.25, "ESGD": -0.25},                # developed ex-US
    {"EEM": 0.25, "ESGE": -0.25},                # emerging markets
)


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "DSI", "SUSA", "ESGD", "ESGE"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        target: dict[str, float] = {}
        for leg in LEGS:
            priced = all(pd.notna(close[t]) for t in leg)
            for ticker, weight in leg.items():
                target[ticker] = weight if priced else 0.0
        return target
