"""S&P 500 50/200-day exponential moving average crossover.

Paper: Šonje, V., Alajbeg, D. and Bubaš, Z. (2011), "Efficient market
hypothesis: is the Croatian stock market as (in)efficient as the U.S. market",
Financial Theory and Practice 35(3), 301-326. doi:10.3326/fintp.35.3.3

Rules (meta.json "rules"):
1. The signal is computed from daily closing values of the S&P 500 index
   (^GSPC, signal only, weight always 0). The traded instrument is SPY.
2. At each daily close, compute a 50-day and a 200-day exponential moving
   average of the index close, each as EMA_t = K * P_t + (1 - K) * EMA_(t-1)
   with K = 2 / (N + 1), where N is 50 or 200. Each average is started at the
   first available close (our choice) and uses all history up to the decision
   date.
3. When the 50-day EMA crosses above the 200-day EMA, put 100% of NAV into SPY.
   The trade is made at the next session's close.
4. When the 50-day EMA crosses below the 200-day EMA, sell the whole SPY
   position and go to cash. The trade is made at the next session's close.
5. The position is all or nothing (SPY weight 1.0 or 0.0, never short) and is
   held unchanged between crossovers. At the first decision date, take the
   position implied by the current order of the two averages: long if the 50-day
   is above the 200-day, otherwise cash (our choice). In the paper's samples the
   rule was out of the market roughly 30% to 40% of the time.

Implementation notes
* expanding = True, so both averages start at the first close in the history and
  use every close up to the decision date. ewm(span=N, adjust=False) is the
  recursion of rule 2. Missing index values are dropped.
* The wanted position is long if the last non-zero value of EMA50 - EMA200 is
  positive. This holds the position until the opposite crossover, and an exact
  tie does not count as a crossover. No state is kept between calls.
* The wanted position is compared with ctx.holdings: a trade is sent only when
  they differ, otherwise None is returned and nothing is rebalanced.
* With fewer than 200 index closes the strategy holds cash.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
SIGNAL = "^GSPC"
FAST_SPAN = 50
SLOW_SPAN = 200


class Strategy(BaseStrategy):
    universe = ["SPY", "^GSPC"]
    rebalance = "D"
    lookback = SLOW_SPAN
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        index_close = prices[SIGNAL].dropna()
        want_long = False
        if len(index_close) >= SLOW_SPAN:
            fast = index_close.ewm(span=FAST_SPAN, adjust=False).mean()
            slow = index_close.ewm(span=SLOW_SPAN, adjust=False).mean()
            spread = (fast - slow).to_numpy()
            signed = spread[spread != 0.0]
            want_long = signed.size > 0 and bool(signed[-1] > 0.0)

        is_long = ctx.holdings.get(TRADED, 0.0) > 0.0
        if want_long == is_long:
            return None
        return {TRADED: 1.0 if want_long else 0.0}
