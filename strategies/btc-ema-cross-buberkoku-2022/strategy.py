"""Bitcoin 10/20-day EMA crossover.

Paper: Büberkökü, Ö. (2022), "Examining The Performance Of Technical Analysis
Trading Strategies Applied To Cryptocurrency Markets", Fenerbahçe Üniversitesi
Sosyal Bilimler Dergisi 2(2), 258-272.
https://dergipark.org.tr/tr/pub/fbujoss/issue/74823/1163488

Rules (meta.json "rules"):
1. Every UTC calendar day, after the daily close, compute the 10-day and 20-day
   exponential moving averages of BTC-USD daily closes, today's close included.
   Each uses smoothing factor 2/(N+1) and is updated recursively over all
   available history (formula and starting value are our choice).
2. If the 10-day average is greater than or equal to the 20-day average, set the
   BTC-USD target weight to 1.0, i.e. 100% of NAV (full investment is our
   choice).
3. If the 10-day average is below the 20-day average, set the weight to 0 and
   keep everything in cash; never go short. The rule is expected to be out of
   the market on roughly 40-50% of days.
4. Re-evaluate the signal from closing prices every day, with no stop-loss,
   extra filter or volatility scaling.

Implementation notes
* expanding = True, so the averages run over all history up to the decision
  date. Each starts at the first available close (ewm with adjust=False).
* Missing closes are dropped before averaging.
* With fewer than 20 closes the weight is 0.
* A target weight is returned on every daily decision date. A tie is long.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
FAST_SPAN = 10
SLOW_SPAN = 20


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = SLOW_SPAN
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKER].dropna()
        if len(closes) < SLOW_SPAN:
            return {TICKER: 0.0}
        fast = closes.ewm(span=FAST_SPAN, adjust=False).mean().iloc[-1]
        slow = closes.ewm(span=SLOW_SPAN, adjust=False).mean().iloc[-1]
        return {TICKER: 1.0 if fast >= slow else 0.0}
