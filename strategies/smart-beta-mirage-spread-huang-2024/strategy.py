"""Long market, short live smart beta ETF basket.

Paper: Huang, S., Song, Y. and Xiang, H. (2024), "The Smart Beta Mirage",
Journal of Financial and Quantitative Analysis 59(6), 2515-2546.
doi:10.1017/s0022109023000674

Rules (meta.json "rules"):
1. At each month-end, set the target weights.
2. SPY gets a weight of +0.50.
3. Each of MTUM, QUAL, VLUE, USMV, LRGF, GSLC and JPUS gets a weight of
   -0.50/7 (about -0.0714), so the short leg totals -0.50.
4. Gross exposure is 1.0 and the position is always on, so there is no timing
   signal.
5. Trades are executed as the engine does, at the next session's close.
6. The strategy is always invested and holds the same positions every month,
   so the monthly rebalance only restores the target weights.

Implementation notes
* The weights do not depend on prices. Every monthly decision, and the engine's
  forced first decision (not a month-end), returns the same fixed targets.
* lookback = 5 sessions. No signal needs history. The short lookback keeps the
  backtest start as early as the youngest ETFs (LRGF, GSLC and JPUS, all
  launched in 2015) allow.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "SPY"
SHORT_TICKERS = ["MTUM", "QUAL", "VLUE", "USMV", "LRGF", "GSLC", "JPUS"]
LONG_WEIGHT = 0.50
SHORT_TOTAL = 0.50


class Strategy(BaseStrategy):
    universe = ["SPY", "MTUM", "QUAL", "VLUE", "USMV", "LRGF", "GSLC", "JPUS"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        short_weight = -SHORT_TOTAL / len(SHORT_TICKERS)
        target = {LONG_TICKER: LONG_WEIGHT}
        for ticker in SHORT_TICKERS:
            target[ticker] = float(short_weight)
        return target
