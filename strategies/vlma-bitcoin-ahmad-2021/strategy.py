"""Bitcoin 5/15-day moving average crossover in 15-day trading periods (VLMA(5, 15, 0.01)).

Paper: Ahmad, I., Ahmad, M. O., Alqarni, M. A., Almazroi, A. A. and Khalil,
M. I. K. (2021), "Using algorithmic trading to analyze short term profitability
of Bitcoin", PeerJ Computer Science 7, e337. doi:10.7717/peerj-cs.337

Rules (meta.json "rules"):
1. Trade only BTC-USD, using daily closing prices. Decide every calendar day at
   the UTC close. The position is either 1.0 (all capital in Bitcoin) or 0 (all
   in cash), never short.
2. On each day compute the short average as the simple mean of the last 5 daily
   closes and the long average as the simple mean of the last 15 daily closes,
   both including that day. The averages use the full price history, including
   days before the current trading period, and are taken on the dollar price of
   Bitcoin (our choice).
3. Divide the calendar into consecutive, non-overlapping trading periods of 15
   calendar days, counted from 1 January 2011 (our choice of anchor). Each
   period starts in cash, whatever was held or signalled before it.
4. Buy signal: the short average crosses the upper band from below, meaning that
   today it is greater than 1.01 times the long average and on the previous day
   it was not greater than 1.01 times that day's long average. On such a day
   within a period, set the weight to 1.0.
5. Sell signal: the short average crosses the lower band from above, meaning
   that today it is less than 0.99 times the long average and on the previous
   day it was not less than 0.99 times that day's long average. On such a day
   set the weight to 0. A sell signal while in cash does nothing.
6. Between signals keep the position, and allow further buys and sells within
   the same period. On the 15th day of each period set the weight to 0
   regardless of any signal, closing any open position (our choice). The
   strategy is expected to be out of the market well over half the time.

Implementation notes
* No state is kept: every call starts in cash on the first day of the current
  period and walks forward through its crossings up to the decision date.
* The day's offset in its period is (date - 2011-01-01).days modulo 15 (0 to 14).
  Offset 14 is the 15th day.
* A crossing on the first day of a period counts; it is compared with the last
  day of the prior period.
* A crossing needs both averages on that day and on the day before (16 closes).
* The explicit weight is returned every day. Orders fill at the next close, so
  the end-of-period exit fills on the first day of the next period.
* lookback = 40 days covers the longest need (14 earlier days of the period, the
  day before it and the 15-day average, 30 closes).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
SHORT_DAYS = 5
LONG_DAYS = 15
BAND = 0.01
PERIOD_DAYS = 15
ANCHOR = pd.Timestamp("2011-01-01")


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        offset = (ctx.date - ANCHOR).days % PERIOD_DAYS
        if offset == PERIOD_DAYS - 1:
            return {TICKER: 0.0}

        close = prices[TICKER]
        short_avg = close.rolling(SHORT_DAYS).mean()
        long_avg = close.rolling(LONG_DAYS).mean()
        valid = long_avg.notna() & long_avg.shift(1).notna()

        above = short_avg > (1.0 + BAND) * long_avg
        below = short_avg < (1.0 - BAND) * long_avg
        buy = valid & above & ~above.shift(1, fill_value=False)
        sell = valid & below & ~below.shift(1, fill_value=False)

        in_period = prices.index >= ctx.date - pd.Timedelta(days=offset)
        position = 0.0
        for is_buy, is_sell in zip(buy[in_period], sell[in_period]):
            if is_buy:
                position = 1.0
            elif is_sell:
                position = 0.0
        return {TICKER: position}
