"""Bitcoin 18/47-day exponential moving average crossover.

Paper: Chen, A., Wang, Z. and Yang, M. (2023), "Testing the Applicability of the
Technical Trading Strategy in the Cryptocurrency Market", Journal of Finance and
Economics 11(4), 195-234. doi:10.12691/jfe-11-4-2

Rules (meta.json "rules"):
1. Trade Bitcoin (BTC-USD) only, with one decision on every calendar day after
   that day's close. The crossover uses a fast span of 18 days and a slow span
   of 47 days, the pair the authors report as best for Bitcoin.
2. Compute both exponential moving averages of daily closes over all history up
   to the decision date: EMA_today = 2/(n+1) x close_today + (n-1)/(n+1) x
   EMA_yesterday, with n = 18 and n = 47, each started at the first available
   close (our choice).
3. When the 18-day average is above the 47-day average (it has crossed it from
   below), the target weight is 1.0, the whole capital in Bitcoin. This also
   applies on the first decision date if the fast average is already above the
   slow one (our choice). No percentage band and no confirmation days are
   applied (our choice).
4. When the 18-day average is below the 47-day average, the target weight is 0
   (all cash); the strategy never sells short. If the two are exactly equal,
   keep the previous position (our choice). The rule is expected to be out of
   the market a large part of the time, roughly 40 to 50 per cent of days (our
   expectation, not a figure from the paper).
5. The signal uses only closes up to the decision date, and the trade is made on
   the following day.

Implementation notes
* expanding = True: both averages run over every close the engine holds, so
  "the first available close" is the first row of the engine's history.
* pandas ewm(span=n, adjust=False).mean() is exactly the recursion in rule 2.
* lookback = 47 is the least history the first decision needs (our reading: one
  slow span).
* The position follows the state of the two averages (above or below), so no
  crossover flag is stored. Exactly equal averages return None (no change).
* The engine fills at the next session's close (rule 5), so the signal adds no
  lag of its own.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
FAST_SPAN = 18
SLOW_SPAN = 47


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = SLOW_SPAN
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        if close.empty:
            return None
        fast = float(close.ewm(span=FAST_SPAN, adjust=False).mean().iloc[-1])
        slow = float(close.ewm(span=SLOW_SPAN, adjust=False).mean().iloc[-1])
        if fast > slow:
            return {TICKER: 1.0}
        if fast < slow:
            return {TICKER: 0.0}
        return None
