"""SAD winter season effect in Taiwan stocks (EWT).

Paper: Wang, C.-P., Huang, H.-H. and Chen, Y. (2012), "Investor SAD Sentiment
and Stock Returns in Taiwan", Emerging Markets Finance and Trade 48(S2).
doi:10.2753/ree1540-496x48s203

Rules (meta.json "rules"):
1. Decide each trading day (daily rebalance) using the calendar date of that
   day's close.
2. If the date falls from December 21 through March 20 inclusive (winter
   recovery season in the northern hemisphere), set the EWT weight to 1.0.
3. On all other dates (March 21 to December 20) set the weight to 0 and hold
   cash.
4. The strategy is expected to be out of the market about 75% of the time.
5. No shorting and no leverage.

Implementation notes
* The season test compares month and day of ctx.date only:
  (month == 12 and day >= 21) or month in (1, 2) or (month == 3 and day <= 20).
* The target is 1.0 in season and 0 otherwise. When the held position already
  matches the target (long EWT in season, flat out of season), the strategy
  returns None ("no change"). A single fully invested asset stays at weight 1.0
  as its price moves, so this is the same portfolio as re-sending 1.0 every day,
  without placing zero-size orders.
* The decision on date t executes at the next session's close (engine EXEC_LAG),
  so entry and exit trades land one session after the season boundary.
* Prices are not used for the signal; lookback is kept minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWT"
IN_SEASON_WEIGHT = 1.0


def _in_winter_season(date: pd.Timestamp) -> bool:
    month, day = date.month, date.day
    return (month == 12 and day >= 21) or month in (1, 2) or (month == 3 and day <= 20)


class Strategy(BaseStrategy):
    universe = ["EWT"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        in_season = _in_winter_season(ctx.date)
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if in_season == held:
            return None
        return {TICKER: IN_SEASON_WEIGHT if in_season else 0.0}
