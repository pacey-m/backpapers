"""Option Expiration Week.

Source: Chris Stivers, Licheng Sun (2013), "Returns and Option Activity over the Option-
Expiration Week for S&P 100 Stocks".

Rules (meta.json "rules"):
1. The expiration week is the one with the third Friday of the month.
2. Buy 100% SPY at the last close before that week and sell at Friday's close.
3. Around a market holiday the trade can fall one session later.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context


def in_expiration_week(day: pd.Timestamp) -> bool:
    """Is the Friday of this weekday's week the third Friday of its month?"""
    friday = day + pd.Timedelta(days=4 - day.day_of_week)
    return 15 <= friday.day <= 21


class Strategy(BaseStrategy):
    universe = ['SPY']
    rebalance = "D"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        # An order fills at the next close, so it first earns the return of the session after that.
        hold = in_expiration_week(ctx.date + pd.offsets.BusinessDay(2))
        return None if hold == ("SPY" in ctx.holdings) else {"SPY": 1.0 if hold else 0.0}
