"""Ethereum 2/25-day moving average crossover, five-day long or short.

Paper: Hudson, R. S. and Urquhart, A. (2021), "Technical trading and
cryptocurrencies", Annals of Operations Research 297, 191-220.
doi:10.1007/s10479-019-03357-1

Rules (meta.json "rules"):
1. Trade only ETH-USD. This is the rule the authors select as best in sample for
   Ethereum. Evaluate it once every calendar day on daily closes at 24:00 UTC
   (decision time "close"); the order fills one minute later.
2. At each day's close compute the fast average (mean of the last 2 daily closes,
   including today's) and the slow average (mean of the last 25 daily closes,
   including today's).
3. Buy signal: on a day when the fast average is above the slow average and on
   the previous day it was not above it (no percentage band, one day of
   confirmation). Hold a long position of 100% of NAV for 5 days, then return to
   neutral.
4. Sell signal: on a day when the fast average is below the slow average and on
   the previous day it was not below it (no band, one day of confirmation). Hold
   a short position of -100% of NAV for 5 days, then return to neutral.
5. Neutral means zero weight, with everything in cash. The strategy is expected
   to be out of the market a large part of the time, since it holds a position
   only in the five days after a crossing.
6. The target weight set at the close of day t applies from that close to the
   next. It is the direction of the most recent signal among days t-4 to t
   (inclusive), or 0 if there is none. An opposite signal inside a holding window
   therefore reverses the position at once and restarts the 5-day count (our
   choice).

Implementation notes
* Intraday mode with one "1Day" bar per UTC day and the single decision "close",
  so each row of ``prices`` is a daily close and the last row is day t.
* The function is stateless: the signals of days t-4..t are recomputed from the
  closes on every call.
* The target weight is returned every day, including 0 (rule 6). A held short is
  therefore reset to -100% of NAV each day, and the engine charges costs on the
  small amount traded.
* 30 closes are the minimum: the slow average at day t-5 (needed to detect a
  crossing on day t-4) uses closes t-29..t-5. With fewer, the weight is 0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ETH-USD"
FAST_DAYS = 2
SLOW_DAYS = 25
HOLD_DAYS = 5
MIN_CLOSES = SLOW_DAYS + HOLD_DAYS


class Strategy(BaseStrategy):
    universe = ["ETH-USD"]
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["close"]
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER]
        if len(close) < MIN_CLOSES:
            return {TICKER: 0.0}

        fast = close.rolling(FAST_DAYS).mean()
        slow = close.rolling(SLOW_DAYS).mean()
        above = fast > slow
        below = fast < slow
        buy = above & ~above.shift(1, fill_value=False)
        sell = below & ~below.shift(1, fill_value=False)

        # +1 on a buy day, -1 on a sell day, 0 otherwise; only days t-4..t count.
        signal = buy.astype(float) - sell.astype(float)
        recent = signal.iloc[-HOLD_DAYS:]
        fired = recent[recent != 0.0]
        weight = float(fired.iloc[-1]) if len(fired) > 0 else 0.0
        return {TICKER: weight}
