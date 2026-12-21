"""January effect: emerging minus developed country ETFs.

Paper: Eduah, N., Debrah, G., Aidoo, E. K. and Mettle, F. O. (2024),
"Comparative analysis of stochastic seasonality, January effect and market
efficiency between emerging and industrialized markets", Heliyon.
doi:10.1016/j.heliyon.2024.e28301

Rules (meta.json "rules"):
1. Long leg: nine emerging-market ETFs (EWZ, EWW, INDA, TUR, EZA, FXI, EWY,
   EWT, THD), each weight +0.5/9. Short leg: eleven developed-market ETFs
   (EWJ, EWG, EWU, EWC, EWA, EWQ, EWI, EWP, EWL, EWD, SPY), each weight
   -0.5/11. Gross exposure is 1.0.
2. Rebalance monthly on the last session of each month. If the month just
   ending is December, set the target weights above, so the trade fills at the
   next session's close at the start of January.
3. On the last session of January, set all weights to 0 (cash). All other
   months hold zero weight.
4. The strategy is invested one month in twelve and flat otherwise. Cash
   earns nothing.

Implementation notes
* The target weights are set only when the decision date is a month-end in
  December. Every other decision returns all zeros, which closes the January
  position at the end of January and keeps the book flat the rest of the year.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end, so it returns zeros. The regular December month-end
  decision that follows it sets the January position.
* The weights are fixed, as the rules state. The engine guarantees that every
  universe ticker is priced on every decision date, so there is no
  renormalisation for missing prices.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

EMERGING = ["EWZ", "EWW", "INDA", "TUR", "EZA", "FXI", "EWY", "EWT", "THD"]
DEVELOPED = ["EWJ", "EWG", "EWU", "EWC", "EWA", "EWQ", "EWI", "EWP", "EWL", "EWD", "SPY"]
LEG_GROSS = 0.5
ENTRY_MONTH = 12  # the month-end of December sets the January position


class Strategy(BaseStrategy):
    universe = EMERGING + DEVELOPED
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.is_month_end and ctx.date.month == ENTRY_MONTH:
            long_w = LEG_GROSS / len(EMERGING)
            short_w = -LEG_GROSS / len(DEVELOPED)
            target = {t: float(long_w) for t in EMERGING}
            target.update({t: float(short_w) for t in DEVELOPED})
            return target
        return {t: 0.0 for t in self.universe}
