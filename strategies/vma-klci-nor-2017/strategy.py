"""Variable-length moving average rule on Malaysian stocks (3/60 days, no band).

Paper: Mohd Nor, S. and Wickremasinghe, G. B. (2017), "Market efficiency and
technical analysis during different market phases: further evidence from
Malaysia", Investment Management and Financial Innovations 14(2-2), 359-366.
doi:10.21511/imfi.14(2-2).2017.07

Rules (meta.json "rules"):
1. Signal series: daily closes of the FTSE Bursa Malaysia KLCI (^KLSE), using
   only days on which the index has a close. On each such day compute the simple
   average of the last 3 closes and of the last 60 closes, both including that
   day's close.
2. A day is a buy-signal day when the 3-day average is above the 60-day average
   (no band), and a sell-signal day when it is below. If they are exactly equal,
   the position does not change.
3. Each buy signal is a trade of 2% of capital. The target weight in EWM is 0.02
   times the number of buy-signal days since the most recent sell-signal day,
   capped at 50 slices (a weight of 1.0). Adding one slice per buy-signal day is
   our choice.
4. On a sell-signal day the whole position is closed (weight 0). The strategy is
   long only and never shorts; capital not in EWM stays in cash. ^KLSE always has
   weight 0. It is expected to be fully out of the market for a substantial part
   of the time, whenever the index is in a downtrend.
5. Decide every session using index closes up to and including that day, and
   trade at the next session's close. If the target weight is the same as on the
   previous decision, or there is no new index close, make no change.

Implementation notes
* A missing ^KLSE value, or one exactly equal to the previous value (an index
  level carried over a Malaysian holiday), is not counted as an index day.
* ``prices`` has NYSE sessions only, so index closes on days when New York is
  shut are not seen.
* The previous decision's target is recomputed from the index closes before
  today's.
* If nothing is held and the target is above zero (the first decision), the
  target is set even if it has not changed. This waits for a new index close.
* lookback = 260 sessions: the window holds either the latest sell-signal day or
  more than 50 buy-signal days after it, so the capped count does not depend on
  older history.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "EWM"
SIGNAL = "^KLSE"
FAST_DAYS = 3
SLOW_DAYS = 60
SLICE = 0.02
MAX_SLICES = 50


def _slices(spread: np.ndarray) -> int:
    """Buy-signal days since the latest sell-signal day, capped (NaN counts as neither)."""
    sells = np.flatnonzero(spread < 0.0)
    start = int(sells[-1]) + 1 if sells.size else 0
    return min(int(np.count_nonzero(spread[start:] > 0.0)), MAX_SLICES)


class Strategy(BaseStrategy):
    universe = ["EWM", "^KLSE"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        raw = prices[SIGNAL].dropna()
        klci = raw[raw.ne(raw.shift())]
        if klci.empty or klci.index[-1] != prices.index[-1]:
            return None  # no new index close today

        fast = klci.rolling(FAST_DAYS).mean()
        slow = klci.rolling(SLOW_DAYS).mean()
        spread = (fast - slow).to_numpy()

        today = _slices(spread)
        previous = _slices(spread[:-1])
        first_entry = today > 0 and TRADED not in ctx.holdings
        if today == previous and not first_entry:
            return None
        return {TRADED: float(today * SLICE), SIGNAL: 0.0}
