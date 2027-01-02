"""Crypto day-of-the-week effects (significant pandemic-era weekdays).

Paper: Sahu, S., Fonseca Ramírez, A. and Kim, J.-M. (2024), "Exploring Calendar
Anomalies and Volatility Dynamics in Cryptocurrencies: A Comparative Analysis of
Day-of-the-Week Effects before and during the COVID-19 Pandemic", Journal of Risk
and Financial Management 17, 351. doi:10.3390/jrfm17080351

The paper measures the weekday pattern; the trading rule built on it is ours.

Rules (meta.json "rules"):
1. Universe: BTC-USD, BNB-USD, ETH-USD, SOL-USD, XRP-USD, USDT-USD, USDC-USD and
   BUSD-USD. Each coin has a fixed slot of 1/8 of NAV (our choice). On a weekday
   listed for it the coin's weight is +1/8 (long) or -1/8 (short); on every other
   day its weight is 0 and that slot stays in cash.
2. A weekday means the UTC calendar day over which the return is earned, from the
   previous day's close to that day's close. The rule decides daily: on date t it
   sets the weights for the weekday of t+2, because the order trades at the close
   of t+1 and earns the return of day t+2 (our choice of timing, fixed by the
   engine's execution).
3. Bitcoin (BTC-USD): long on Tuesdays.
4. Binance Coin (BNB-USD): long on Sundays.
5. Ethereum (ETH-USD): long on Tuesdays and Thursdays.
6. Solana (SOL-USD): short on Wednesdays.
7. XRP (XRP-USD): long on Tuesdays and Fridays.
8. Tether (USDT-USD): short on Mondays and Thursdays, long on Fridays and
   Saturdays.
9. USD Coin (USDC-USD): short on Mondays, long on Fridays, Saturdays and Sundays.
10. Binance USD (BUSD-USD): short on Mondays, long on Fridays and Saturdays.
11. Cardano and Dogecoin had no significant weekday in this period and are not
    traded. No filter, stop or volatility scaling is applied.

Implementation notes
* Weekdays are numbered Monday = 0 to Sunday = 6. The target weekday is that of
  the decision date plus two calendar days.
* The full weight vector is returned on every call, so a coin not listed for the
  target day is closed. On consecutive listed days with the same sign the position
  stays open at its 1/8 target (only the price drift is traded).
* A coin without a valid (finite, positive) price on the decision date gets weight
  0; its slot stays in cash and is not redistributed.
* Only the decision date's close is needed, so lookback = 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SLOT = 1.0 / 8.0
MON, TUE, WED, THU, FRI, SAT, SUN = range(7)

# {ticker: {weekday the return is earned: direction}}
SIGNS: dict[str, dict[int, int]] = {
    "BTC-USD": {TUE: 1},
    "BNB-USD": {SUN: 1},
    "ETH-USD": {TUE: 1, THU: 1},
    "SOL-USD": {WED: -1},
    "XRP-USD": {TUE: 1, FRI: 1},
    "USDT-USD": {MON: -1, THU: -1, FRI: 1, SAT: 1},
    "USDC-USD": {MON: -1, FRI: 1, SAT: 1, SUN: 1},
    "BUSD-USD": {MON: -1, FRI: 1, SAT: 1},
}


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "BNB-USD", "ETH-USD", "SOL-USD", "XRP-USD", "USDT-USD", "USDC-USD", "BUSD-USD"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target_day = (ctx.date + pd.Timedelta(days=2)).day_of_week
        close = prices.iloc[-1]
        result: dict[str, float] = {}
        for ticker in self.universe:
            price = float(close.get(ticker, math.nan))
            valid = math.isfinite(price) and price > 0.0
            result[ticker] = SLOT * SIGNS[ticker].get(target_day, 0) if valid else 0.0
        return result
