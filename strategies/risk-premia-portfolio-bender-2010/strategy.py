"""Equal-weighted portfolio of style and asset-class risk premia (ETF spreads).

Paper: Bender, J., Briand, R., Nielsen, F. and Stefek, D. (2010), "Portfolio of
Risk Premia: A New Approach to Diversification", The Journal of Portfolio
Management 36(2), 17-25. doi:10.3905/jpm.2010.36.2.017

Rules (meta.json "rules"):
1. Define eight premium spreads, each held as a long leg and a short leg:
   Value = long IWD, short IWF; Size = long IWM, short SPY; Momentum = long
   MTUM, short SPY; LowVol = long USMV, short SPY; Credit = long HYG, short IEF;
   Term = long TLT, short SHY; RealEstate = long VNQ, short SPY;
   Commodity = long DBC, short SHY.
2. At each month-end, set each long leg's weight to +0.10 and each short leg's
   weight to -0.10 of NAV. Sum the weights per ticker, since SPY and SHY appear
   in several spreads, and the spreads are always held in the same equal weights.
3. There is no signal and no timing. Total gross exposure is at most 1.6, and
   the remaining capital is uninvested cash earning nothing.
4. Trade at the next session's close after each month-end decision.

Implementation notes
* The net weights are SPY -0.40, SHY -0.20, IWF -0.10, IEF -0.10 and +0.10 for
  IWD, IWM, MTUM, USMV, HYG, TLT, VNQ and DBC: gross 1.6, net -0.2.
* The same target is returned at every monthly decision (including the engine's
  forced first decision, which is not a month-end), so positions that drifted
  during the month are reset to the fixed weights.
* Execution at the next session's close is the engine's EXEC_LAG; prices are
  not used by the rule, so lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG_WEIGHT = 0.10

SPREADS: list[tuple[str, str]] = [
    ("IWD", "IWF"),   # Value
    ("IWM", "SPY"),   # Size
    ("MTUM", "SPY"),  # Momentum
    ("USMV", "SPY"),  # Low volatility
    ("HYG", "IEF"),   # Credit
    ("TLT", "SHY"),   # Term
    ("VNQ", "SPY"),   # Real estate
    ("DBC", "SHY"),   # Commodity
]


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF", "IWM", "SPY", "MTUM", "USMV",
                "HYG", "IEF", "TLT", "SHY", "VNQ", "DBC"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        for long_leg, short_leg in SPREADS:
            target[long_leg] += LEG_WEIGHT
            target[short_leg] -= LEG_WEIGHT
        return {t: float(w) for t, w in target.items()}
