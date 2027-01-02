"""Equal-weighted commodity futures basket, rebalanced monthly.

Paper: Sanders, D. R. and Irwin, S. H. (2011), "'Investing' in Commodity Futures
Markets: Are the Lambs Being Led to Slaughter?", Proceedings of the NCCC-134
Conference on Applied Commodity Price Analysis, Forecasting, and Market Risk
Management. doi:10.22004/ag.econ.285338

Rules (meta.json "rules"):
1. Universe: nine commodity futures that correspond to the paper's ten markets
   with history back to the start of its sample, leaving out oats: corn (ZC=F),
   wheat (ZW=F), soybeans (ZS=F), soybean meal (ZM=F), soybean oil (ZL=F),
   cotton (TT=F), sugar (YO=F), cocoa (CJ=F) and copper (HG=F).
2. At the last session of each month, set every market to the same long notional
   weight, 1/9 of NAV, so that gross exposure is 100% of NAV. If a market has no
   price on that date, split the 100% equally among the markets that do (our
   choice).
3. The portfolio is long only and has no signal, filter, stop or volatility
   scaling: it is always invested and is never out of the market. Between
   month-ends the weights are left to drift.
4. Each position is held in the front contract and moved to the next contract
   before expiry, following the engine's roll schedule (our choice). Returns are
   the futures price returns of the contract held, with no interest on
   collateral.

Implementation notes
* A market has a price if its value on the decision date (the last row of
  ``prices``) is not missing. Price levels are never used, as the series are
  back-adjusted.
* The full target vector is returned at every decision, so drifted weights are
  reset to equal. A market without a price gets weight 0.
* The engine's one forced initial decision, before the reporting start, need not
  be a month-end; the same equal weights are set there.
* If no market at all has a price, there is nothing to split the 100% among, so
  positions are left unchanged.
* Rolling and collateral returns (rule 4) are handled by the engine.
* No history is needed, so lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

GROSS_EXPOSURE = 1.0


class Strategy(BaseStrategy):
    universe = ["ZC=F", "ZW=F", "ZS=F", "ZM=F", "ZL=F", "TT=F", "YO=F", "CJ=F", "HG=F"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        latest = prices.iloc[-1]
        available = [t for t in self.universe if pd.notna(latest[t])]
        if not available:
            return None
        share = GROSS_EXPOSURE / len(available)
        return {t: (share if t in available else 0.0) for t in self.universe}
