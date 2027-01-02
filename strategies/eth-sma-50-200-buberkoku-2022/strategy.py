"""Ethereum 50/200-day moving average crossover.

Paper: Büberkökü, Ö. (2022), "Examining The Performance Of Technical Analysis
Trading Strategies Applied To Cryptocurrency Markets", Fenerbahçe Üniversitesi
Sosyal Bilimler Dergisi 2(2), 258-272.
https://dergipark.org.tr/tr/pub/fbujoss/issue/74823/1163488

Rules (meta.json "rules"):
1. Trade only ETH-USD. Every UTC calendar day, recompute the signal from the
   daily closes up to and including that day.
2. Compute the 50-day and the 200-day simple moving averages, each the
   equal-weighted mean of the most recent 50 or 200 daily closes including the
   current one. No position is taken until 200 closes exist.
3. If the 50-day average is greater than or equal to the 200-day average, hold
   ETH-USD with a weight of 100% of NAV.
4. Otherwise sell and hold cash (weight 0), never short. The rule is expected to
   be out of the market on roughly 40% of days (our estimate, not a figure from
   the paper).

Implementation notes
* The averages use the last 200 non-missing closes in the window. With fewer
  than 200, the weight is zero.
* lookback = 200 calendar days, the length of the slow average, so the first
  signal comes as soon as the 200th close exists.
* The share of days out of the market in rule 4 is an expectation, not a
  condition, so nothing in the code enforces it.
* The target (1.0 or 0.0) is returned every day. The trade executes at the close
  of the following day (engine convention).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ETH-USD"
FAST_DAYS = 50
SLOW_DAYS = 200
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = SLOW_DAYS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKER].dropna().to_numpy()
        if len(closes) < SLOW_DAYS:
            return {TICKER: 0.0}
        fast = float(closes[-FAST_DAYS:].mean())
        slow = float(closes[-SLOW_DAYS:].mean())
        return {TICKER: LONG_WEIGHT if fast >= slow else 0.0}
