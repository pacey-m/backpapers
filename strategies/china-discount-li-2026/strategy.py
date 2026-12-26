"""China-risk discount spread: US-listed Chinese firms vs NASDAQ-100.

Paper: Li, L., Liang, K. and Cornell, B. (2026), "How Markets Price China Risk:
Evidence from the Valuation Discount of US-Listed Chinese Firms", The Journal
of Investing. doi:10.3905/joi.2026.021

Rules (meta.json "rules"):
1. Rebalance at the last session of each month.
2. Hold +50% of NAV in PGJ (the US-listed Chinese firms, the discounted side).
3. Hold -50% of NAV in QQQ (a short position in the NASDAQ-100, the
   developed-market comparison group).
4. There is no timing signal: both positions are held at all times and reset to
   +50% and -50% at each month-end. Gross exposure is 100% and net exposure is
   zero; the rest of the capital stays in cash.

Implementation notes
* Every call returns the target weights, including the engine's forced initial
  decision (which need not be a month-end).
* If either price is missing on the decision date, both positions are set to
  zero, so that one leg is never held without the other.
* No price history is needed, so lookback = 1 (the decision date's close).
* The paper studies valuation multiples, not a trading rule; this spread is the
  test defined in meta.json.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "PGJ"
SHORT_TICKER = "QQQ"
LEG_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = ["PGJ", "QQQ"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if pd.isna(close[LONG_TICKER]) or pd.isna(close[SHORT_TICKER]):
            return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
        return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
