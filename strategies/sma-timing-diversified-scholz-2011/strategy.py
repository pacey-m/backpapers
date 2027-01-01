"""5-day moving average timing on the S&P 500.

Paper: Scholz, P. and Walther, U. (2011), "The trend is not your friend! Why
empirical timing success is determined by the underlying's price characteristics
and market efficiency is irrelevant", CPQF Working Paper Series No. 29, Frankfurt
School of Finance & Management.
https://www.econstor.eu/bitstream/10419/55525/1/665568843.pdf

Rules (meta.json "rules"):
1. Market: the S&P 500, one of the 35 national and regional equity indices in the
   paper. The signal uses daily closes of the index (^GSPC); the position is held
   in SPY. ^GSPC is never traded.
2. Every session, compute the 5-day simple moving average as the unweighted mean
   of the five index closes before today; today's close is not part of the
   average. The paper tests 5, 10, 20, 38, 50, 100 and 200 days without naming a
   main one; 5 is the first it lists (our choice).
3. Buy signal: if today's index close is greater than or equal to that average,
   hold SPY with 100% of NAV (our choice of position size). If already invested,
   leave the position unchanged.
4. Sell signal: if today's index close is below the average, close the position
   and hold cash, which earns nothing. In the paper's simulations on this market
   the rule is invested only about half of the time.
5. There are no short positions, stop-losses or other limits on exposure.
   Decisions are made daily on closes, and orders execute at the next session's
   close (our engine's timing).

Implementation notes
* Missing ^GSPC values are dropped first. The decision date's close is the last
  remaining value and the average uses the five values before it.
* With fewer than 6 index closes the strategy stays in cash.
* "Already invested" is read from ctx.holdings; returning None then avoids any
  rebalancing.
* lookback = 10 sessions covers the 6 closes needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 5
TRADED = "SPY"
SIGNAL = "^GSPC"
INVESTED_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^GSPC"]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        index_close = prices[SIGNAL].dropna()
        if len(index_close) < SMA_DAYS + 1:
            return {TRADED: 0.0}

        close = float(index_close.iloc[-1])
        average = float(index_close.iloc[-(SMA_DAYS + 1):-1].mean())

        if close < average:
            return {TRADED: 0.0}
        if ctx.holdings.get(TRADED, 0.0) != 0.0:
            return None
        return {TRADED: INVESTED_WEIGHT}
