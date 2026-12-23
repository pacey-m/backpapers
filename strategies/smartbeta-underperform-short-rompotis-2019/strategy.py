"""Short smart beta ETFs against the market.

Paper: Rompotis, G. G. (2019), "A performance evaluation of smart beta exchange
traded funds", International Journal of Financial Markets and Derivatives.
doi:10.1504/ijfmd.2019.104079

Rules (meta.json "rules"):
1. Universe: SPY (market leg) and the short basket MTUM, QUAL, USMV, VLUE,
   SPLV, RPV, DVY.
2. At each month-end session, set the SPY target weight to +0.50.
3. Set each of the seven smart beta ETFs to -0.50/7 (about -0.0714), so the
   basket totals -0.50.
4. Gross exposure is 1.0 and the net exposure is zero. Hold the weights
   unchanged until the next month-end.
5. The strategy is always invested, with no signal-based timing.

Implementation notes
* rebalance = "M": the engine calls ``weights`` on the last session of each
  month (plus one forced initial decision), and the fixed target weights are
  restored each time. Between month-ends the holdings drift with prices.
* No price signal is used, so ``lookback`` is minimal. It must still cover
  every ticker, so the backtest starts once all seven ETFs have history.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
SHORT_BASKET = ["MTUM", "QUAL", "USMV", "VLUE", "SPLV", "RPV", "DVY"]
LONG_WEIGHT = 0.50
SHORT_TOTAL = -0.50


class Strategy(BaseStrategy):
    universe = ["SPY", "MTUM", "QUAL", "USMV", "VLUE", "SPLV", "RPV", "DVY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        short_each = SHORT_TOTAL / len(SHORT_BASKET)
        target = {MARKET: LONG_WEIGHT}
        for ticker in SHORT_BASKET:
            target[ticker] = float(short_each)
        return target
