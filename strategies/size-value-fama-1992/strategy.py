"""Size and value: small-cap value minus large-cap growth.

Paper: Fama, E. F. and French, K. R. (1992), "The Cross-Section of Expected
Stock Returns", The Journal of Finance 47(2), 427-465. doi:10.2307/2329112

Rules (meta.json "rules"):
1. Instruments: IWN (small-cap value, long leg) and IWF (large-cap growth,
   short leg).
2. On the last session of each month, set the target weight of IWN to +1.0
   (long 100% of NAV) and of IWF to -1.0 (short 100% of NAV), for a gross
   exposure of 2.0 and a net dollar exposure of zero.
3. There is no timing signal, lookback or filter: the same targets are restored
   every month. Membership of the size and value groups is determined by the
   index reconstitution inside each ETF.
4. If either ETF has no price on the decision date, hold no position in either.

Implementation notes
* rebalance = "M" makes the engine call weights on the last session of each
  month. The engine's one forced initial decision (not a month-end) gets the
  same targets, so the portfolio is invested when reporting starts.
* lookback = 1: only the decision date's close is needed, to check that both
  ETFs have a price.
* "Hold no position" is read as a target of zero for both (any open position is
  closed), not as keeping the existing positions.
* The targets sum to exactly 2.0 in absolute value, the engine's gross limit.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "IWN"
SHORT_TICKER = "IWF"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["IWN", "IWF"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if pd.isna(close[LONG_TICKER]) or pd.isna(close[SHORT_TICKER]):
            return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
