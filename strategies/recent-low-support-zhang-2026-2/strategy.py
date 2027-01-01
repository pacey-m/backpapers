"""Recently set 20-day low as support, next-session open to close.

Paper: Zhang, H. (2026), "Testing the Premises Behind Popular Technical-Analysis
Scripts under Pre-Registration", arXiv:2612.02302.

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, IWM, NVDA, AAPL, MSFT, AMZN, GOOGL, META, TSLA and AVGO.
   Every session, each name is evaluated once at the close using daily bars up
   to and including that session.
2. For each name, find the lowest daily low price over the last 20 sessions,
   including the decision session (using the daily low is our choice).
3. Recency condition: count the sessions since that low was set (0 = the
   decision session; if the same low occurs more than once, use the latest one,
   our choice). The condition holds if the count is 3 or less.
4. Proximity condition: the name's closing price is no more than 2% above that
   20-day low, that is close / low - 1 <= 0.02 (measuring from the close is our
   choice). A name qualifies only if both the recency and proximity conditions
   hold. No other filter is applied.
5. Decide at the close: give each of the N qualifying names a long weight of 1/N
   (equal split of 100% of NAV), filled at the next session's open. At one
   minute before that session's close, set all positions to zero so they are
   sold at the close. Then repeat the evaluation at that close. If no name
   qualifies, stay in cash.

Implementation notes
* Intraday engine with daily bars. The "close" decision sees the current
  session's bar and its orders fill at the next session's open. The "close-1"
  decision returns no positions, which sells everything at the close. This also
  applies on early-close days.
* A name needs 20 priced sessions (low and close) before it can qualify.
* A name that qualifies on consecutive sessions is sold at the close and bought
  again at the next open; it is not carried overnight.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOW_WINDOW = 20
MAX_SESSIONS_SINCE_LOW = 3
MAX_DISTANCE = 0.02


class Strategy(BaseStrategy):
    universe = [
        "SPY", "QQQ", "IWM", "NVDA", "AAPL", "MSFT",
        "AMZN", "GOOGL", "META", "TSLA", "AVGO",
    ]
    rebalance = "I"
    decision_times = ["close-1", "close"]
    bar = "1Day"
    fields = ["low", "close"]
    lookback = LOW_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # One minute before the close: sell everything at the close.
        if not ctx.is_close:
            return {}

        lows = prices["low"]
        closes = prices["close"]
        qualifying: list[str] = []
        for ticker in self.universe:
            window = lows[ticker].iloc[-LOW_WINDOW:].to_numpy(dtype=float)
            close = float(closes[ticker].iloc[-1])
            if len(window) < LOW_WINDOW or not np.isfinite(window).all() or not np.isfinite(close):
                continue
            # Searching backwards picks the latest of tied lows.
            sessions_since = int(np.argmin(window[::-1]))
            low = float(window.min())
            if low <= 0.0:
                continue
            if sessions_since <= MAX_SESSIONS_SINCE_LOW and close / low - 1.0 <= MAX_DISTANCE:
                qualifying.append(ticker)

        if not qualifying:
            return {}
        weight = 1.0 / len(qualifying)
        return {ticker: weight for ticker in qualifying}
