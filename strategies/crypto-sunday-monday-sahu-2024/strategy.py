"""Crypto Weekend Turn: long Sunday, short Monday.

Paper: Sahu, S., Fonseca Ramírez, A. and Kim, J.-M. (2024), "Exploring Calendar
Anomalies and Volatility Dynamics in Cryptocurrencies: A Comparative Analysis of
Day-of-the-Week Effects before and during the COVID-19 Pandemic", Journal of Risk
and Financial Management 17, 351. doi:10.3390/jrfm17080351

The paper measures weekday coefficients and tests no trade; the trading rule is
ours (see meta.json "replication").

Rules (meta.json "rules"):
1. Universe: the ten coins of the paper, BUSD-USD, BTC-USD, BNB-USD, ADA-USD,
   DOGE-USD, ETH-USD, SOL-USD, USDT-USD, USDC-USD and XRP-USD. Each coin has a
   fixed slot of 1/10 of NAV (equal weights are our choice). A coin with no price
   on the decision date gets weight zero, and its slot stays in cash (our choice).
2. A weekday is a UTC calendar day, and its return runs from the previous day's
   24:00 UTC close to its own 24:00 UTC close. The strategy decides every day, and
   orders fill at the next day's close, so the weights decided on day d are meant
   to earn the return of day d+2.
3. On each Friday decision, set every available coin to +1/10. The order fills at
   Saturday's close, so the basket is held long over Sunday (trading it this way
   is our choice).
4. On each Saturday decision, set every available coin to -1/10. The order fills
   at Sunday's close, turning the long basket into a short one that is held over
   Monday (trading it this way is our choice).
5. On every other decision day (Sunday to Thursday), set all weights to zero. The
   portfolio is therefore in cash from Monday's close to Saturday's close, about
   five days in seven (our choice).

Implementation notes
* The weekday is that of the decision date ctx.date (Monday = 0, Friday = 4,
  Saturday = 5).
* A coin is "available" if its close on the decision date (the last row of
  prices) is present. Missing prices are not forward-filled, and the other slots
  are not rescaled.
* Explicit weights are returned on every decision, never "no change".
* No price history is needed beyond the decision date, so lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FRIDAY = 4
SATURDAY = 5
SLOT = 0.10


class Strategy(BaseStrategy):
    universe = [
        "BUSD-USD",
        "BTC-USD",
        "BNB-USD",
        "ADA-USD",
        "DOGE-USD",
        "ETH-USD",
        "SOL-USD",
        "USDT-USD",
        "USDC-USD",
        "XRP-USD",
    ]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = ctx.date.day_of_week
        if weekday == FRIDAY:
            slot = SLOT
        elif weekday == SATURDAY:
            slot = -SLOT
        else:
            return {t: 0.0 for t in self.universe}

        close = prices.iloc[-1]
        return {t: (slot if pd.notna(close[t]) else 0.0) for t in self.universe}
