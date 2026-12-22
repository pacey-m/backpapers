"""January effect in Indonesia: EIDO minus SPY spread.

Paper: Iskamto, D. (2016), "Anomaly Pasar Pada Bursa Efek Indonesia",
Jurnal Tepak Manajemen Bisnis.
https://jtmb.ejournal.unri.ac.id/index.php/JTMB/article/download/3013/2945

Rules (meta.json "rules"):
1. At the last session of each December, set weights EIDO +0.5 and SPY -0.5.
2. Hold these weights through January.
3. At the last session of January, set both weights to 0.
4. In all other months hold no position (cash).
5. Rebalance monthly at the last session of each month; the engine fills at
   the next session close.

Implementation notes
* The position is chosen from the calendar month of the decision date: a
  December decision targets EIDO +0.5 / SPY -0.5, and any other month
  (January included) targets 0 for both. Because the fill is at the next
  session's close, the spread is held from the first session of January to
  the first session of February.
* The engine's one forced first decision (two sessions before 2018-01-01) is
  not a month-end, but it falls in late December 2017. Following the simplest
  reading (use the decision date's month), it opens the January spread.
* Prices are not used by the rule; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "EIDO"
SHORT_TICKER = "SPY"
LEG_WEIGHT = 0.5
ENTRY_MONTH = 12  # December month-end opens the January position


class Strategy(BaseStrategy):
    universe = ["EIDO", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month == ENTRY_MONTH:
            return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
        return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
