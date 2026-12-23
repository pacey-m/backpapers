"""Size-portfolio momentum spread (small vs large caps).

Paper: Amel-Zadeh, A. (2010), "The Return of the Size Anomaly: Evidence from
the German Stock Market", European Financial Management.
doi:10.1111/j.1468-036x.2010.00581.x

Rules (meta.json "rules"):
1. At each month-end, compute the 6-month total return of IWM and of SPY from
   adjusted closes (close today divided by close 126 sessions earlier, minus 1).
2. If IWM's 6-month return is higher than SPY's, hold +50% in IWM and -50% in SPY.
3. Otherwise hold +50% in SPY and -50% in IWM.
4. Gross exposure is 100% and net exposure is 0%. Hold until the next month-end,
   when the rule is recomputed.

Implementation notes
* lookback = 127 sessions: today's close plus the close 126 sessions earlier.
* Ties (equal returns) go to SPY long, per rule 3 ("otherwise").
* The engine's forced initial decision (not a month-end) applies the same rule
  on its latest close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 126
LEG = 0.50


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY"]
    rebalance = "M"
    lookback = LOOKBACK_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        now = prices.iloc[-1]
        then = prices.iloc[-(LOOKBACK_SESSIONS + 1)]
        ret = now / then - 1.0
        if float(ret["IWM"]) > float(ret["SPY"]):
            return {"IWM": LEG, "SPY": -LEG}
        return {"SPY": LEG, "IWM": -LEG}
