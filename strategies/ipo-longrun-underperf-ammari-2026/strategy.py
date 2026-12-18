"""Long-run IPO underperformance: short IPO ETF vs market.

Paper: Ammari, Z. and El Aaroubi, S. (2026), "Sous-évaluation initiale et
performance à long terme des introductions en bourse : cas de la Bourse de
Casablanca", African Scientific Journal. doi:10.5281/zenodo.24826067

Rules (meta.json "rules"):
1. At each month-end, set target weights: IPO = -0.5 and SPY = +0.5.
2. The position is held every month, with no signal filter. Monthly
   rebalancing only trims drift back to these weights.
3. Gross exposure is 1.0, and the rest of the capital stays in uninvested
   cash earning nothing.

Implementation notes
* The same target weights are returned at every decision, including the
  engine's forced first decision (which is not a month-end). Between
  month-ends the holdings drift with prices.
* Prices are not used by the rule; lookback is kept small (the engine still
  requires it to be a positive int).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

IPO_WEIGHT = -0.5
SPY_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["IPO", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"IPO": IPO_WEIGHT, "SPY": SPY_WEIGHT}
