"""Bitcoin 200-day trend filter for small accounts.

Paper: Beirne, E. (2026), "Trading Small: Efficient Systematic Strategies for
Accounts under $5,000", SSRN. doi:10.2139/ssrn.7797440

Rules (meta.json "rules"):
1. Decide once per UTC day, using the daily close of BTC-USD.
2. Compute the 200-day simple moving average of the daily close, including the
   current day's close.
3. If the close is strictly above the 200-day average, set the BTC-USD weight
   to 1.0 (fully long).
4. Otherwise set the weight to 0 and hold cash, which earns nothing.
5. No shorting and no leverage. The strategy is expected to be out of the
   market roughly 35-45% of the time.
6. Trades execute at the next session's close at the engine's crypto cost
   (handled by the engine).

Implementation notes
* Crypto runs on the 24/7 calendar, so "D" means one decision per UTC day and
  the 200-day average covers 200 calendar days (the last 200 rows, including
  the decision day's close).
* The target is 1.0 or 0.0. When the target matches the current position
  (read from ctx.holdings), the strategy returns None so nothing is traded.
  With a single asset at weight 1.0 there is no cash, so the position cannot
  drift away from 1.0 and this has the same effect as re-sending 1.0 every day.
* If fewer than 200 valid closes are available (never expected, since BTC-USD
  data start in 2014), the strategy holds cash.
* lookback = 210 days, so the window always contains 200 closes.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
SMA_DAYS = 200
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 210

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        if len(close) < SMA_DAYS:
            target = 0.0
        else:
            sma = float(close.iloc[-SMA_DAYS:].mean())
            last = float(close.iloc[-1])
            if math.isfinite(sma) and math.isfinite(last) and last > sma:
                target = LONG_WEIGHT
            else:
                target = 0.0

        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if (target > 0.0) == held:
            return None
        return {TICKER: target}
