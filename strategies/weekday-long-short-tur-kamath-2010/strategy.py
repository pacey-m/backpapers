"""Day-of-the-week effect on Turkish equities (TUR ETF).

Paper: Kamath, R. R. and Liu, C. (2010), "An Investigation of the
Day-of-the-Week Effect on the Istanbul Stock Exchange of Turkey", Journal of
International Business Research.

Rules (meta.json "rules"):
1. Decide at each session close, daily, using only the weekday of that session.
2. At the close of Friday (or the last session of the week if Friday is a
   holiday), go long TUR with weight +1.0 (executed at the next session's close,
   so this captures Monday's return as the next day's return is not in the
   position; see notes).
3. At the close of Monday, go short TUR with weight -1.0 to hold through Tuesday.
4. At the close of Tuesday, move to cash (weight 0) and stay in cash through
   Wednesday, Thursday.
5. At the close of Thursday, go long TUR with weight +1.0 to hold through Friday.
6. Weekday signals: Thursday close -> +1; Friday close -> +1; Monday close -> -1;
   Tuesday close -> 0; Wednesday close -> 0.
7. Expected to be in the market about 60% of the time, flat the rest.

Implementation notes
* The weekday is that of the decision date (ctx.date). The order fills at the
  next session's close, so the position chosen on day t earns day t+1's return.
* "Last session of the week if Friday is a holiday" is read as: whenever
  ctx.is_week_end is true, the signal is +1, whatever the weekday. Otherwise the
  weekday mapping of rule 6 applies. No other holiday adjustment is made (for
  example, if Monday is a holiday no short is opened that week, because no
  session falls on a Monday).
* When the target has the same direction as the current position (e.g. long at
  Thursday's close and still long at Friday's close), the strategy returns None
  so the position is kept as is instead of being re-traded back to exactly 1.0.
"""
from __future__ import annotations

from engine.interface import BaseStrategy, Context

import pandas as pd

TICKER = "TUR"
# Monday = 0 ... Friday = 4
WEEKDAY_SIGNAL = {0: -1.0, 1: 0.0, 2: 0.0, 3: 1.0, 4: 1.0}
WEEK_END_SIGNAL = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.is_week_end:
            target = WEEK_END_SIGNAL
        else:
            target = WEEKDAY_SIGNAL.get(int(ctx.date.day_of_week), 0.0)

        current = float(ctx.holdings.get(TICKER, 0.0))
        if (target > 0 and current > 0) or (target < 0 and current < 0) or (
            target == 0 and current == 0
        ):
            return None
        return {TICKER: float(target)}
