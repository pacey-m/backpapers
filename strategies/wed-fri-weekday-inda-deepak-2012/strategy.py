"""Nifty weekday effect: long INDA through the Wednesday and Friday sessions.

Paper: Deepak, R. S. N. and Viswanath, N. S. M. (2012), "Seasonality and
Sensitivity of NSE Nifty - An Econometric Analysis". Manipal eprints 146460,
https://eprints.manipal.edu/146460/

Rules (meta.json "rules"):
1. Universe: INDA only. Decide at each session close (daily rebalance) and set
   the target weight for INDA.
2. Trades execute at the next session's close. To earn the Wednesday
   close-to-close return (Tuesday close to Wednesday close), the position must
   be entered at Tuesday's close and exited at Wednesday's close. To earn
   Friday's return (Thursday close to Friday close), enter at Thursday's close
   and exit at Friday's close.
3. Target weights by decision-day weekday: Monday = 1.0 (fills at Tuesday's
   close, so Wednesday's return is earned). Tuesday = 0.0 (exits at Wednesday's
   close). Wednesday = 1.0 (fills at Thursday's close, so Friday's return is
   earned). Thursday = 0.0 (exits at Friday's close). Friday = 0.0.
4. If a decision day's weekday does not map directly because of a holiday, use
   the weekday of the session date. Never hold more than 1.0 of INDA, and never
   short.
5. Capital not in INDA stays in cash, which earns nothing. The strategy is
   expected to be invested about 40% of sessions and out about 60%.

Implementation notes
* The weekday is that of the decision date ctx.date (Monday = 0). Each session
  simply follows its own weekday, so holidays need no special handling (rule 4).
* The target weight is sent on every decision, as rule 1 says. In the rare case
  of two consecutive "1.0" decisions (e.g. Monday then Wednesday when Tuesday is
  a holiday), the position is reset to exactly 1.0, a tiny drift trade.
* The signal uses no price history; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
# Target weight by decision-date weekday (Monday = 0 ... Friday = 4).
WEEKDAY_WEIGHT = {0: 1.0, 1: 0.0, 2: 1.0, 3: 0.0, 4: 0.0}


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(pd.Timestamp(ctx.date).day_of_week)
        return {TICKER: float(WEEKDAY_WEIGHT.get(weekday, 0.0))}
