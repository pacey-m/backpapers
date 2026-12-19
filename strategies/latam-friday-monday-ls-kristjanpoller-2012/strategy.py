"""Latin America Friday-long / Monday-short weekday spread.

Paper: Kristjanpoller, W. (2012), "Day of the Week Effect in Latin American
Stock Markets", Revista de Analisis Economico 27(1), 71-89.
doi:10.4067/s0718-88702012000100004

Rules (meta.json "rules"):
1. Universe: equal-weight basket of EWZ, EWW, ECH, EPU. Each ETF gets weight
   1/4 of the leg's gross exposure.
2. Rebalance daily. Trades fill at the next session's close, so decisions are
   made one session earlier than the return being targeted.
3. On each decision date that falls on a Wednesday, set target weights to +0.25
   in each ETF (long basket, gross 1.0). This position is established at
   Thursday's close and earns Friday's close-to-close return.
4. On each decision date that falls on a Thursday, set target weights to -0.25
   in each ETF (short basket, gross 1.0). This fills at Friday's close, exits
   the long basket, and the short earns Monday's close-to-close return.
5. On each decision date that falls on a Friday, set all weights to 0, which
   fills at Monday's close.
6. On Monday and Tuesday decision dates, keep all weights at 0.
7. Decide purely by the weekday of the decision date. If a holiday removes a
   Wednesday or Thursday session, that leg is simply skipped, and positions
   follow whichever decision dates exist.
8. The strategy is in the market roughly 40% of the time, never exceeds gross
   exposure of 1.0, and is net long over Fridays and net short over Mondays.

Implementation notes
* The weekday is read from ctx.date (Monday = 0, ..., Friday = 4).
* Every decision returns explicit target weights (+0.25, -0.25 or 0.0 for all
  four ETFs); re-sending zeros while already flat trades nothing.
* No price signal is used, so lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG_WEIGHT = 0.25
WEDNESDAY = 2
THURSDAY = 3


class Strategy(BaseStrategy):
    universe = ["EWZ", "EWW", "ECH", "EPU"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(ctx.date.day_of_week)
        if weekday == WEDNESDAY:
            w = LEG_WEIGHT
        elif weekday == THURSDAY:
            w = -LEG_WEIGHT
        else:
            w = 0.0
        return {t: float(w) for t in self.universe}
