"""Green-minus-Brown ESG ETF spread.

Paper: Archetti, E., Luetkebohmert, E., Pelger, M. and Rockel, M. (2026),
"How Much Sustainability is Really in Stock Prices?", SSRN working paper.
doi:10.2139/ssrn.7683171

Rules (meta.json "rules"):
1. Instruments: ESGU (long leg) and SPY (short leg).
2. At each month-end session, set target weights ESGU = +1.0 and SPY = -1.0,
   giving a dollar-neutral spread with gross exposure 2.0.
3. Hold the weights until the next month-end and then reset them to the same
   targets. There is no timing filter or signal threshold.
4. Cash earns nothing, and no other instruments are traded.

Implementation notes
* rebalance = "M": the engine calls ``weights`` on the last session of each
  month, and the same fixed targets are returned every time. Between month-ends
  the legs drift with their prices, as rule 3 says.
* The engine's one forced first decision, two sessions before the backtest
  starts, is usually not a month-end. It gets the same targets so the spread is
  in place when reporting begins.
* No signal uses ``prices``, so ``lookback`` is minimal. ESGU has traded since
  2016, so it covers the warm-up period.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "ESGU"
SHORT_TICKER = "SPY"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["ESGU", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
