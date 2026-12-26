"""Equal-weighted factor premia overlay (market-hedged).

Paper: Scott, L. O. and Cavaglia, S. M. F. G. (2017), "A Wealth Management
Perspective on Factor Premia and the Value of Downside Protection", The Journal
of Portfolio Management 43(3). doi:10.3905/jpm.2017.43.3.033

Rules (meta.json "rules"):
1. On the last session of each month, set the target weights below. There is no
   timing signal: the targets are the same every month.
2. US long legs, 10% of NAV each: VLUE (value), MTUM (momentum), QUAL (quality),
   IJR (size, small caps) and USMV (low risk, minimum volatility).
3. Developed ex-US long legs, 10% of NAV each: IVLU (value), IMTM (momentum),
   IQLT (quality), SCZ (size, small caps) and EFAV (low risk, minimum
   volatility).
4. Market hedges: short SPY at -50% of NAV (against the five US legs) and short
   EFA at -50% of NAV (against the five ex-US legs). The hedge is dollar for
   dollar, with no beta adjustment.
5. Gross exposure is 200% of NAV and net exposure is zero. Monthly rebalancing
   restores these target weights.
6. If any of the twelve ETFs has no price on the decision date, hold no
   positions until the next month-end.

Implementation notes
* All weights are multiplied by (1 - 1e-12) so that floating-point summation, in
  any order, cannot push gross exposure above the limit of 2. The effect on the
  positions is negligible.
* The engine's one forced initial decision is not a month-end. The targets are
  constant, so they are set there too (no is_month_end check).
* No history is needed, so lookback = 1 (the decision date's close only).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

US_LONGS = ["VLUE", "MTUM", "QUAL", "IJR", "USMV"]
EX_US_LONGS = ["IVLU", "IMTM", "IQLT", "SCZ", "EFAV"]
HEDGES = ["SPY", "EFA"]
ROUNDING_GUARD = 1.0 - 1e-12
LONG_WEIGHT = 0.10 * ROUNDING_GUARD
HEDGE_WEIGHT = -0.50 * ROUNDING_GUARD


class Strategy(BaseStrategy):
    universe = US_LONGS + EX_US_LONGS + HEDGES
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        latest = prices.iloc[-1].reindex(self.universe)
        if latest.isna().any():
            return {}
        targets = {t: LONG_WEIGHT for t in US_LONGS + EX_US_LONGS}
        targets.update({t: HEDGE_WEIGHT for t in HEDGES})
        return targets
