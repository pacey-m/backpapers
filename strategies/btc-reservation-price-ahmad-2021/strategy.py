"""Bitcoin reservation-price buy-low sell-high in 15-day periods.

Paper: Ahmad, I., Ahmad, M. O., Alqarni, M. A., Almazroi, A. A. and Khalil, M. I. K.
(2021), "Using algorithmic trading to analyze short term profitability of Bitcoin",
PeerJ Computer Science 7, e337. doi:10.7717/peerj-cs.337

Rules (meta.json "rules"):
1. Trade BTC-USD only, on daily closes. The target is either 100% of NAV long or
   100% cash, never short (full-NAV sizing is our choice). The rule is expected to
   be in cash well over a third of the time (our estimate, not a figure from the
   paper).
2. Cut the calendar into consecutive, non-overlapping trading periods of 15
   calendar days. With n = the number of days from 2011-01-01 to the date, the
   period number is floor(n / 15) and the day within the period is (n mod 15) + 1,
   running from 1 to 15 (the non-overlapping layout and the 2011-01-01 anchor are
   our choice).
3. For each period, set the lower bound m to the lowest and the upper bound M to
   the highest daily close of BTC-USD in the immediately preceding 15-day period.
   Both stay fixed for the whole current period (estimating the bounds this way is
   our choice).
4. The reservation price of the period is T = sqrt(m * M), with prices in US
   dollars per Bitcoin (the square-root formula is El-Yaniv's, which the paper
   cites but does not print in the text we have).
5. Buy: while in cash and not yet having traded in this period, the first day among
   days 1 to 13 whose close is at or below T sets the target to 100% long BTC-USD
   (one purchase per period is our choice).
6. Sell: while long, the first day after the purchase signal whose close is at or
   above T sets the target to cash. No further purchase is made until the next
   period begins (one round trip per period is our choice).
7. End of period: on days 14 and 15 the target is cash and no purchase is made, so
   that a position still open is sold at the close of day 15. No position is carried
   into the next period (our choice).

Implementation notes
* The position is rebuilt on every call from the close history: the current
  period's closes up to the decision date are walked through the states waiting,
  long and done. A purchase and a sale never happen on the same day.
* Period and day numbers come from calendar dates, not row counts, so a missing
  row does not shift the periods.
* If the preceding period has fewer than 10 closes (data gaps or the start of the
  history), the strategy stays in cash (our choice).
* While the target is long and BTC-USD is already held, the position is kept
  (None), so it is not rebalanced every day.
* lookback = 35 days covers the preceding period and the current one.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
ANCHOR = pd.Timestamp("2011-01-01")
PERIOD_DAYS = 15
LAST_BUY_DAY = 13
MIN_PREVIOUS_CLOSES = 10


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 35

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        today = (ctx.date - ANCHOR).days
        period, offset = divmod(today, PERIOD_DAYS)
        if offset + 1 > LAST_BUY_DAY:
            return {TICKER: 0.0}

        close = prices[TICKER].dropna()
        numbers = (close.index - ANCHOR).days.to_numpy()
        periods = numbers // PERIOD_DAYS
        values = close.to_numpy()

        previous = values[periods == period - 1]
        if len(previous) < MIN_PREVIOUS_CLOSES:
            return {TICKER: 0.0}
        threshold = math.sqrt(float(previous.min()) * float(previous.max()))

        is_long = False
        for price in values[periods == period]:
            if not is_long:
                # Every day walked here is at most day 13 (checked above).
                is_long = bool(price <= threshold)
            elif price >= threshold:
                return {TICKER: 0.0}  # sold: no further purchase this period

        if not is_long:
            return {TICKER: 0.0}
        if ctx.holdings.get(TICKER, 0.0) > 0.0:
            return {TICKER: None}
        return {TICKER: 1.0}
