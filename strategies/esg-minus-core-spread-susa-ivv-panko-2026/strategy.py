"""ESG ETF minus core S&P 500 ETF spread (long SUSA, short IVV).

Paper: Panko, M. and Sopko, J. (2026), "Downside Protection or Lower Beta?
Long-Run Evidence from a US Environmental, Social and Governance Equity ETF",
Journal of Applied Economic Sciences 21(5), 1667-1680.
doi:10.57017/jaes.v21.5(95).07

Rules (meta.json "rules"):
1. At each month-end session, set target weights: SUSA +1.0 and IVV -1.0 of
   NAV (gross exposure 2.0, dollar-neutral).
2. Hold until the next month-end and re-set the same weights; trades occur
   only to correct drift.
3. No signal, filter or leverage scaling is used. The position is always on.

Implementation notes
* rebalance = "M": the engine calls ``weights`` on the last session of each
  month (plus one forced initial decision, which is not a month-end); every
  call returns the same fixed targets, so only drift since the last month-end
  is traded.
* The returned gross exposure is exactly 2.0, the engine's maximum. Between
  month-ends the legs drift with prices; the engine does not re-normalise them.
* Prices are not used by the rule; lookback is set to a small positive value.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "SUSA"
SHORT_TICKER = "IVV"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["SUSA", "IVV"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {LONG_TICKER: float(LONG_WEIGHT), SHORT_TICKER: float(SHORT_WEIGHT)}
