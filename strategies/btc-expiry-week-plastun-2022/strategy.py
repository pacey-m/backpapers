"""Bitcoin derivative expiration week.

Paper: Plastun, A., Khomutenko, L. and Bashlai, S. (2022), "Is There Any
Witching in the Cryptocurrency Market?", Journal of Risk and Financial
Management 15, 92. doi:10.3390/jrfm15020092

Rules (meta.json "rules"):
1. Trade only BTC-USD. The position is either 100% of NAV long Bitcoin or
   entirely in cash (full investment is our choice).
2. The expiration day of a month is its last Friday, the monthly expiry of CME
   Bitcoin futures and options (our choice: the paper does not state the date).
   There is one expiration day in every calendar month.
3. The expiration week is the Monday-to-Sunday calendar week (UTC) that
   contains that Friday (the Monday-to-Sunday boundary is our choice). A week
   belongs to the month of its Friday, even if its weekend falls in the next
   month.
4. Be long Bitcoin from the start of each expiration week to its end, and hold
   cash in all other weeks. No other filter, stop or scaling. The strategy is
   expected to be out of the market roughly three quarters of the time.
5. Execution: decide daily and trade at the next day's close. On date t the
   target is 100% BTC-USD if date t+2 lies in an expiration week, otherwise 0%.
   The purchase therefore fills at the close of the Sunday before the expiration
   week, and the sale at the close of the Sunday that ends it.

Implementation notes
* The signal uses only the calendar date, which is known in advance, so looking
  two days ahead is not look-ahead bias. Prices are not used.
* The Friday of the week containing d = t + 2 is d + (4 - day of week) days
  (Monday = 0). It is the month's last Friday if the Friday a week later falls
  in another month.
* A trade is sent only when the target differs from the current position;
  otherwise the method returns None ("no change").
* An expiry moved to Thursday by a holiday stays in the same week, so it needs
  no special handling.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
DAYS_AHEAD = 2
FRIDAY = 4
LONG_WEIGHT = 1.0


def in_expiration_week(day: pd.Timestamp) -> bool:
    """True if the Monday-to-Sunday week of ``day`` holds its month's last Friday."""
    friday = day + pd.Timedelta(days=FRIDAY - day.day_of_week)
    return (friday + pd.Timedelta(days=7)).month != friday.month


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target_long = in_expiration_week(ctx.date + pd.Timedelta(days=DAYS_AHEAD))
        held_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if target_long == held_long:
            return None
        return {TICKER: LONG_WEIGHT if target_long else 0.0}
