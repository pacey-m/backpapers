"""US market lead on emerging Asian country ETFs.

Paper: Lin, H.-Y. (2012), "Dynamic Stock Return-Volume Relation: Evidence from
Emerging Asian Markets", Bulletin of Economic Research.
doi:10.1111/j.1467-8586.2011.00428.x

Rules (meta.json "rules"):
1. Universe: SPY (signal only, weight always 0) and six ETFs: EWY, EWT, EWS,
   EWM, EIDO, THD.
2. Every session, compute SPY's one-day return r = close[t]/close[t-1]-1 on the
   decision date.
3. If r > 0, set each of the six ETFs to +1/6 (total gross 1.0, long).
4. If r < 0, set each of the six ETFs to -1/6 (short basket, total gross 1.0).
5. If r == 0, keep the previous weights.
6. Execution is at the next session's close, as in the engine. Expect the
   position to be long about 55% of the time and short the rest.

Implementation notes
* "Set each ETF to +/-1/6" is read literally: on every session with r != 0 the
  basket is reset to exactly +/-1/6 per ETF (so drift is rebalanced daily).
* r == 0 returns None (no trade, positions kept). On the first decision, with
  nothing held, this leaves the portfolio in cash. A NaN return (too little
  history) is treated the same way.
* SPY is always given weight 0.
* lookback = 5 sessions; only the last two closes are used.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
BASKET = ["EWY", "EWT", "EWS", "EWM", "EIDO", "THD"]
LEG = 1.0 / len(BASKET)


class Strategy(BaseStrategy):
    universe = ["SPY", "EWY", "EWT", "EWS", "EWM", "EIDO", "THD"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        spy = prices[SIGNAL]
        if len(spy) < 2:
            return None
        prev, last = float(spy.iloc[-2]), float(spy.iloc[-1])
        if not (math.isfinite(prev) and math.isfinite(last)) or prev <= 0.0:
            return None
        r = last / prev - 1.0
        if r > 0.0:
            side = 1.0
        elif r < 0.0:
            side = -1.0
        else:
            return None
        out = {t: side * LEG for t in BASKET}
        out[SIGNAL] = 0.0
        return out
