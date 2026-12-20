"""SAD daylight calendar on US equity index futures.

Paper: Murgea, A. (2016), "Seasonal affective disorder and the Romanian stock
market", Economic Research-Ekonomska Istrazivanja.
doi:10.1080/1331677x.2016.1164924

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, YM=F, each given an equal share of gross exposure 1
   (1/3 each) while a position is on.
2. Decide each session (daily rebalance) from the calendar date of the
   decision date.
3. If the date is from 23 September through 20 December inclusive: target
   weight -1/3 in each of the three futures (short).
4. If the date is from 21 December through 20 March inclusive (crossing the
   year boundary): target weight +1/3 in each (long).
5. On all other dates (21 March to 22 September): all weights 0 (flat).
6. Expected to be invested about 50% of the year, and flat the rest. Total
   absolute weight never exceeds 1.

Implementation notes
* Only the month and day of ctx.date are used; prices are not needed for the
  signal. The engine executes at the next session's close.
* The rules give a target weight every session, so the target is returned on
  every decision date. Weights are therefore reset to exactly +/-1/3 each day
  rather than left to drift. This also keeps rule 6 (gross never above 1)
  true at every rebalance.
* While flat, an empty dict is returned, so nothing is held.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["ES=F", "NQ=F", "YM=F"]
LEG = 1.0 / 3.0
SHORT_START = (9, 23)   # inclusive
SHORT_END = (12, 20)    # inclusive
LONG_START = (12, 21)   # inclusive
LONG_END = (3, 20)      # inclusive


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "YM=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        md = (int(ctx.date.month), int(ctx.date.day))
        if SHORT_START <= md <= SHORT_END:
            w = -LEG
        elif md >= LONG_START or md <= LONG_END:
            w = LEG
        else:
            return {}
        return {t: float(w) for t in TICKERS}
