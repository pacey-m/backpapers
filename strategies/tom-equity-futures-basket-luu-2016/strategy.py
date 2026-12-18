"""Turn-of-month equity index futures basket.

Paper: Luu, C. T., Pham, C. H. and Pham, L. (2016), "Seasonality Effect on the
Vietnamese Stock Exchange", International Journal of Financial Research 7(3),
28-40. doi:10.5430/ijfr.v7n3p28

Rules (meta.json "rules"):
1. Define the turn-of-month window per calendar month: it starts with the return
   of the last NYSE session of the month (day -1) and ends with the return of the
   4th NYSE session of the next month (day +4). That covers 6 session returns:
   day -1 and days +1 to +4.
2. The position is held from the close of the session before day -1 (day -2) to
   the close of day +4. Because orders fill at the next session's close, the
   entry decision is made at the close of day -3 and the exit decision at the
   close of day +3.
3. While the position is on, hold ES=F, NQ=F and YM=F long at +1/3 of NAV each
   (gross exposure 1.0). Otherwise all weights are 0.
4. Rebalance daily. On each decision date, compute the target weights for the
   state that should hold after the next session's fill: long if the next
   session's close lies in [day -2 close, day +4 close), flat otherwise.
5. The session index within the month is taken from the NYSE session calendar.
6. There is no leverage beyond gross 1.0, no shorting and no stops.

Implementation notes
* The session calendar comes from ctx (the published NYSE schedule):
  day -3 / -2 / -1 are decision dates with ctx.sessions_left_in_month equal to
  2 / 1 / 0, and day +k is ctx.session_of_month == k. This replaces rule 5's
  optional weekday-minus-holidays inference.
* Following rules 2 and 4 (half-open interval), the target is long on decision
  dates day -3, -2, -1, +1 and +2, and flat from day +3 onward. The decision at
  day +3 is the exit, filling at the close of day +4, so the held returns are
  day -1 and days +1 to +4. (The extraction notes say "long through day +3",
  which would hold one session too long and contradicts rules 2 and 4; the
  rules are followed.)
* Entry/exit style: weights are sent only when the state changes; otherwise
  None keeps the positions (drifting with prices, no daily re-normalisation).
  The current state is read from ctx.holdings.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["ES=F", "NQ=F", "YM=F"]
WEIGHT = 1.0 / 3.0
LAST_ENTRY_SESSION_LEFT = 2   # day -3: two sessions remain after it in the month
LAST_LONG_SESSION_OF_MONTH = 2  # day +2: last decision whose fill (day +3) is in the window


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        want_long = (
            ctx.sessions_left_in_month <= LAST_ENTRY_SESSION_LEFT
            or ctx.session_of_month <= LAST_LONG_SESSION_OF_MONTH
        )
        held = [t for t in TICKERS if ctx.holdings.get(t, 0.0) != 0.0]

        if want_long:
            if len(held) == len(TICKERS):
                return None
            return {t: WEIGHT for t in TICKERS}

        if not held:
            return None
        return {t: 0.0 for t in TICKERS}
