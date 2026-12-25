"""Regional ESG ETF minus parent-index ETF spread.

Paper: Giese, G., Lee, L.-E., Melas, D., Nagy, Z. and Nishikawa, L. (2019),
"Performance and Risk Analysis of Index-Based ESG Portfolios", The Journal of
Index Investing 9(4). doi:10.3905/jii.2019.9.4.046

Rules (meta.json "rules"):
1. Universe: three pairs: (ESGU, SPY), (ESGD, EFA), (ESGE, EEM).
2. On the last session of each month, set target weights: +25% in each ESG ETF
   (ESGU, ESGD, ESGE) and -25% in the paired conventional ETF (SPY, EFA, EEM).
3. Gross exposure is 150%, net exposure is 0%, and the remaining capital is
   uninvested cash.
4. Weights are reset to these fixed values each month-end. There is no signal
   or timing.

Implementation notes
* The weights are fixed, so the only price input used is the decision date's
  close, which checks that all six ETFs are priced. The extraction notes say to
  hold nothing until all six have prices. If any close is missing or not
  positive, the strategy returns zero weights. The engine normally never passes
  a missing price, so this is only a safeguard.
* The engine also makes one forced first decision, which is not a month-end.
  The same fixed weights are set there.
* lookback is small (5 sessions) because no history is needed. This keeps the
  late start caused by ESGD and ESGE (launched mid-2016) as short as possible.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [("ESGU", "SPY"), ("ESGD", "EFA"), ("ESGE", "EEM")]
LEG_WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["ESGU", "SPY", "ESGD", "EFA", "ESGE", "EEM"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        for t in self.universe:
            value = float(close.get(t, math.nan)) if t in prices.columns else math.nan
            if not math.isfinite(value) or value <= 0.0:
                return {ticker: 0.0 for ticker in self.universe}
        out: dict[str, float] = {}
        for esg, parent in PAIRS:
            out[esg] = LEG_WEIGHT
            out[parent] = -LEG_WEIGHT
        return out
