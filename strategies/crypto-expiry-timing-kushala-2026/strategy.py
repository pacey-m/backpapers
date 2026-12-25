"""Crypto monthly options-expiry entry (last Friday, five-day hold).

Paper: Kushala, A. V. L. (2026), "A Study on Rupee Cost Averaging Through
Flexible SIPs", Zenodo. doi:10.5281/zenodo.18546366
(The paper studies the Indian equity market; applying its expiry-timing idea to
crypto is an extension, see meta.json "replication".)

Rules (meta.json "rules"):
1. The calendar is the crypto calendar: every UTC calendar day is a session.
   The expiry day of a month is its last Friday (a Friday F such that F plus 7
   calendar days falls in a different month).
2. Decisions are made daily; an order decided on day t is filled at the close of
   day t+1.
3. Entry: if day t+1 is an expiry day (t is the Thursday before the last Friday
   of a month), set the target weights to +0.5 BTC-USD and +0.5 ETH-USD, so the
   position is bought at the expiry day's close.
4. Exit: if day t is 4 calendar days after an expiry day (the following
   Tuesday), set both target weights to 0, so the position is sold at the close
   5 days after entry (the following Wednesday).
5. On every other day return "no change": the position is not rebalanced back to
   equal weights during the holding period, and outside it the portfolio stays in
   cash.
6. No price signal, stop-loss or filter is used, and there are no short
   positions. The strategy is expected to be invested about 5 days a month, so it
   is out of the market roughly 80-85% of the time.

Implementation notes
* Both conditions use calendar arithmetic on the decision date only, so prices
  are not read and lookback is 1.
* The entry and exit conditions never fall on the same day.
* An entry is not backfilled: if the backtest starts inside a holding window,
  the portfolio stays in cash until the next entry date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FRIDAY = 4                 # pandas day_of_week: Monday = 0
SLICE = 0.5                # weight of each coin while invested
DAYS_BEFORE_EXPIRY = 1     # entry is decided this many days before expiry
DAYS_AFTER_EXPIRY = 4      # exit is decided this many days after expiry


def _is_expiry_day(day: pd.Timestamp) -> bool:
    """True if ``day`` is the last Friday of its month."""
    return day.day_of_week == FRIDAY and (day + pd.Timedelta(days=7)).month != day.month


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if _is_expiry_day(ctx.date + pd.Timedelta(days=DAYS_BEFORE_EXPIRY)):
            return {t: SLICE for t in self.universe}
        if _is_expiry_day(ctx.date - pd.Timedelta(days=DAYS_AFTER_EXPIRY)):
            return {t: 0.0 for t in self.universe}
        return None
