"""SMA 50/200 crossover timing on Bitcoin.

Paper: Topiwala, P. (2023), "Surviving Black Swans II: Timing the 2020-2022
Roller Coaster", Journal of Risk and Financial Management 16(2), 106.
doi:10.3390/jrfm16020106

Rules (meta.json "rules"):
1. Each UTC day, using the closes up to and including that day, compute SMA50
   (mean of the last 50 daily closes) and SMA200 (mean of the last 200 daily
   closes) of BTC-USD.
2. If SMA50 > SMA200, the target weight in BTC-USD is +1.0 (fully long,
   unleveraged); otherwise the target weight is 0 and the capital stays in
   cash earning nothing.
3. No shorting and no leverage. Rebalance daily; trades execute at the next
   session close.
4. No signal is produced until 200 closes are available.

Implementation notes
* Crypto runs on the 24/7 calendar, so each row of ``prices`` is one UTC day
  and both averages count calendar days.
* Both SMAs include the decision day's close (the last row of ``prices``).
* The target weight (1.0 or 0.0) is returned every day, as the rules say
  "rebalance daily". With a single asset held at 100% of NAV the weight does
  not drift, so re-sending 1.0 trades essentially nothing.
* NaN closes are dropped; with fewer than 200 valid closes the strategy holds
  cash (weight 0), per rule 4.
* lookback = 210 days leaves a margin above the 200 closes needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
FAST = 50
SLOW = 200
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 210

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        if len(close) < SLOW:
            return {TICKER: 0.0}
        sma_fast = float(close.iloc[-FAST:].mean())
        sma_slow = float(close.iloc[-SLOW:].mean())
        return {TICKER: LONG_WEIGHT if sma_fast > sma_slow else 0.0}
