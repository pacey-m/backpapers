"""3-day RSI reversal on S&P 500 stocks (70/30, long-short, price-weighted).

Paper: Coe, T. S. and Laosethaku, K. (2010), "Should Individual Investors Use
Technical Trading Rules to Attempt to Beat the Market?", American Journal of
Economics and Business Administration 2(3), 201-209.
doi:10.3844/ajebasp.2010.201.209

Rules (meta.json "rules"):
1. On every trading day, work with the stocks that are S&P 500 members on that
   date, using their daily adjusted closes up to and including that day.
2. For each stock, take each day's close-to-close price change. The gain is the
   change if positive and zero otherwise; the loss is the size of the change if
   negative and zero otherwise.
3. Average gains (U) and losses (D) over a 3-day period using Wilder's recursive
   average (our choice of averaging method): start from the simple mean of the
   first 3 values, then U = (2 x previous U + today's gain) / 3, and the same
   for D.
4. The 3-day RSI is 100 x U / (U + D). If U + D is zero, the day gives no signal.
5. A buy signal occurs when the RSI is at or below 30, and a sell signal when it
   is at or above 70.
6. Each stock's position is set by its most recent signal: long after a buy
   signal, short after a sell signal. It is unchanged by further signals of the
   same kind or by RSI values between 30 and 70. A stock that has not yet had a
   signal has no position.
7. Weight the stocks by price, as if holding one share of each: weight =
   position (+1, -1 or 0) x the stock's close / the sum of the closes of all
   current members with a price that day. Gross exposure is therefore at most
   100% of NAV (our choice of scale), and the share of stocks without a signal
   stays in cash.
8. Recompute signals and weights every day. A stock that leaves the index is
   closed, and a new member takes the position given by its most recent signal
   in its price history.

Implementation notes
* No state is kept between calls: every call replays the RSI and the signals over
  the last 260 sessions. The averages are seeded from the first 3 changes of each
  stock in that window; with a 2/3 decay the seed has no visible effect long
  before the decision date, and the window is far longer than the time a 3-day
  RSI goes without reaching 30 or 70.
* Days before a stock's first price are not counted as zero changes.
* A missing close inside a series gives no change and no signal that day (U and D
  are carried over). The next change is measured from the last available close.
* A member with no close on the decision date gets zero weight and is left out of
  the price sum.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RSI_PERIOD = 3
BUY_LEVEL = 30.0
SELL_LEVEL = 70.0


def latest_positions(prices: pd.DataFrame) -> np.ndarray:
    """+1, -1 or 0 per column: the side of the most recent RSI signal."""
    changes = prices.ffill().diff().where(prices.notna()).to_numpy(dtype=float)
    n_stocks = changes.shape[1]
    count = np.zeros(n_stocks, dtype=int)
    up = np.zeros(n_stocks)
    down = np.zeros(n_stocks)
    position = np.zeros(n_stocks)
    for change in changes:
        valid = ~np.isnan(change)
        gain = np.where(change > 0.0, change, 0.0)
        loss = np.where(change < 0.0, -change, 0.0)
        count += valid
        seeding = valid & (count <= RSI_PERIOD)
        running = valid & (count > RSI_PERIOD)
        # Seed: simple mean of the first values; afterwards Wilder's recursion.
        up = np.where(seeding, up + gain / RSI_PERIOD, up)
        down = np.where(seeding, down + loss / RSI_PERIOD, down)
        up = np.where(running, ((RSI_PERIOD - 1) * up + gain) / RSI_PERIOD, up)
        down = np.where(running, ((RSI_PERIOD - 1) * down + loss) / RSI_PERIOD, down)

        total = up + down
        defined = valid & (count >= RSI_PERIOD) & (total > 0.0)
        rsi = np.full(n_stocks, np.nan)
        np.divide(100.0 * up, total, out=rsi, where=defined)
        position = np.where(rsi <= BUY_LEVEL, 1.0, position)
        position = np.where(rsi >= SELL_LEVEL, -1.0, position)
    return position


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1].to_numpy(dtype=float)
        priced = ~np.isnan(close)
        price_sum = float(close[priced].sum())
        if price_sum <= 0.0:
            return {}
        position = latest_positions(prices)
        weights = np.where(priced, position * close, 0.0) / price_sum
        return {ticker: float(w) for ticker, w in zip(prices.columns, weights) if w != 0.0}
