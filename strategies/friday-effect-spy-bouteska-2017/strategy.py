"""Week-of-the-year long-short calendar (Tunisian weeks on African equities).

Paper: Bouteska, A. and Regaieg, B. (2017), "Financial market anomalies:
evidence from Tunisia stock market", Asian Journal of Empirical Research 7(9),
238-250. doi:10.18488/journal.1007/2017.7.9/1007.9.238.250

Rules (meta.json "rules"):
1. Trade one instrument, AFK, as a proxy for the Tunisian TUNINDEX (our choice).
2. Divide each calendar year into 53 weeks by day of year: week k covers days
   7(k-1)+1 to 7k, so week 1 is 1-7 January and week 53 is the short remainder
   at the end of the year (day 365, and day 366 in leap years). A trading
   session belongs to the week that contains its date.
3. Long weeks, those with a positive coefficient marked significant in the
   paper's GARCH(1,1) table (any number of stars): 19, 22, 27, 29, 30, 31, 37,
   38, 39 and 53. During these weeks hold AFK at +100% of NAV.
4. Short weeks, those with a negative coefficient marked significant in the same
   table: 15, 23, 36 and 43. During these weeks hold AFK at -100% of NAV.
5. In all other weeks hold no position (weight 0, our choice). The strategy is
   expected to be out of the market about three quarters of the time.
6. A week's position earns the returns from the last close before the week to
   the last close within it. Decide daily: on each session t, take the date two
   weekdays after t (our choice), find its week number and return that week's
   target weight. The order then fills at the close of the session before the
   first return it is meant to earn.

Implementation notes
* "Two weekdays after t" ignores exchange holidays (pd.offsets.BDay). The week
  number comes from the target date itself, so it can fall in the next year.
* A trade is sent only when the direction (long, short, flat) changes. While the
  held position already has the target's direction, the strategy returns None,
  so it is not re-sized to exactly 100% each day and may drift with the price
  (this matters mainly for the short weeks).
* No price history is needed for the signal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "AFK"
LONG_WEEKS = frozenset({19, 22, 27, 29, 30, 31, 37, 38, 39, 53})
SHORT_WEEKS = frozenset({15, 23, 36, 43})
WEEKDAYS_AHEAD = 2
DAYS_PER_WEEK = 7


class Strategy(BaseStrategy):
    universe = ["AFK"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target_date = ctx.date + pd.offsets.BDay(WEEKDAYS_AHEAD)
        week = (target_date.day_of_year - 1) // DAYS_PER_WEEK + 1

        if week in LONG_WEEKS:
            target = 1.0
        elif week in SHORT_WEEKS:
            target = -1.0
        else:
            target = 0.0

        held = ctx.holdings.get(TICKER, 0.0)
        same_direction = (held > 0.0) == (target > 0.0) and (held < 0.0) == (target < 0.0)
        if same_direction:
            return None
        return {TICKER: target}
