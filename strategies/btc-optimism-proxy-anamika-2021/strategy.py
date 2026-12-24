"""Long Bitcoin while price-based Bitcoin sentiment is optimistic.

Paper: Anamika, A., Chakraborty, M. and Subramaniam, S. (2021), "Does Sentiment
Impact Cryptocurrency?", Journal of Behavioral Finance.
doi:10.1080/15427560.2021.1950723

Rules (meta.json "rules"):
1. Decide daily at the UTC close (24:00 UTC) of each calendar day, using
   BTC-USD daily closes.
2. Compute the 50-day simple moving average of the BTC-USD close, with the
   current day's close included.
3. If the close is above this average, sentiment is treated as optimistic:
   set the BTC-USD weight to +1.0.
4. Otherwise set the BTC-USD weight to 0 (cash, no interest).
5. No short positions and no leverage.
6. The strategy is expected to be out of the market roughly 35-50% of the time.

Implementation notes
* Crypto runs on the 24/7 calendar, so each row of ``prices`` is one UTC day
  and "50-day" means the last 50 daily closes, today's included.
* If fewer than 50 valid closes are available, the strategy holds cash.
* The target is +1.0 or 0.0 each day. When the current position already matches
  the target (fully long, or flat), the strategy returns None so that no trade
  is sent. A single fully invested position stays at 100% of NAV, so nothing is
  lost by not re-sending it.
* Rule 6 is an expectation about the outcome, not a trading rule. Nothing in the
  code enforces it.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
SMA_DAYS = 50
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna()
        if len(closes) < SMA_DAYS:
            target = 0.0
        else:
            sma = float(closes.iloc[-SMA_DAYS:].mean())
            close = float(closes.iloc[-1])
            target = LONG_WEIGHT if close > sma else 0.0

        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if held == (target > 0.0):
            return None
        return {TICKER: target}
