"""Filter rule on individual stocks (0.5% filter, long-short).

Paper: Fama, E. F. and Blume, M. E. (1966), "Filter Rules and Stock-Market
Trading", The Journal of Business 39(1), 226-241. doi:10.1086/294849

Rules (meta.json "rules"):
1. The universe on each decision date is the set of S&P 500 members on that date
   that have a closing price on that date. Let N be the number of such stocks.
2. The filter size is x = 0.005 (0.5%). The signal uses daily adjusted closes and
   is computed separately for each stock.
3. On each decision date, rebuild each stock's position by running the filter
   through all of its non-missing closes in the available history window, oldest
   first, up to and including the decision date.
4. Start in a neutral state, with both the running high and the running low equal
   to the first close in the window.
5. While neutral, for each later close P: first update the running high and
   running low to include P. If P >= running low * (1 + x), the state becomes
   long and the running high is reset to P. Otherwise, if
   P <= running high * (1 - x), the state becomes short and the running low is
   reset to P.
6. While long: set the running high to the larger of itself and P. If
   P <= running high * (1 - x), switch to short and set the running low to P.
7. While short: set the running low to the smaller of itself and P. If
   P >= running low * (1 + x), switch to long and set the running high to P.
8. Target weight is +1/N for a stock in the long state, -1/N for a stock in the
   short state, and 0 for a stock still neutral (for example, one with only one
   close). Stocks that are not current members or have no close on the decision
   date get weight 0.
9. Weights are reset to these targets every session, so gross exposure is at most
   100% of NAV and net exposure depends on how many stocks are long versus short.
   Any capital not used stays in cash and earns nothing.

Implementation notes
* The history window is lookback = 480 sessions. This stays within the index
  price history available before the out-of-sample start (data from 2016).
* The loop runs over sessions and is vectorised across stocks. A missing close
  leaves that stock's state, running high and running low unchanged.
* The state at the start of each session decides which rule applies, so a stock
  changes state at most once per close.
* A full set of targets is returned every session (never "no change"); tickers
  left out, such as former members, get weight 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FILTER = 0.005
NEUTRAL = 0
LONG = 1
SHORT = -1


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 480

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices.to_numpy(dtype=float)
        n_stocks = closes.shape[1]
        state = np.full(n_stocks, NEUTRAL)
        high = np.full(n_stocks, np.nan)
        low = np.full(n_stocks, np.nan)

        for price in closes:
            seen = ~np.isnan(price)
            started = ~np.isnan(high)
            first = seen & ~started
            later = seen & started

            high = np.where(first, price, high)
            low = np.where(first, price, low)

            neutral = later & (state == NEUTRAL)
            is_long = later & (state == LONG)
            is_short = later & (state == SHORT)

            high = np.where(neutral | is_long, np.fmax(high, price), high)
            low = np.where(neutral | is_short, np.fmin(low, price), low)

            up_move = price >= low * (1.0 + FILTER)
            down_move = price <= high * (1.0 - FILTER)

            # From neutral, the long condition is checked first.
            to_long = (neutral & up_move) | (is_short & up_move)
            to_short = (neutral & ~up_move & down_move) | (is_long & down_move)

            state = np.where(to_long, LONG, state)
            state = np.where(to_short, SHORT, state)
            high = np.where(to_long, price, high)
            low = np.where(to_short, price, low)

        priced_today = ~np.isnan(closes[-1])
        count = int(priced_today.sum())
        if count == 0:
            return {}
        return {
            ticker: float(position) / count
            for ticker, position, priced in zip(prices.columns, state, priced_today)
            if priced
        }
