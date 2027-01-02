"""EMA 12/26 crossover on major currencies and gold.

Paper: Коновалова, М.Е., Кузьмина, О.Ю., Лоторева, Н. Н., Кшнякина, М. С. and
Слесаренко, Е.В. (2026), "Evaluating the Effectiveness of Speculative Strategies
Used by Retail Investors in the Forex Market", Economics and Innovation
Management 4(39), 66-75. doi:10.26730/2587-5574-2026-4-66-75

Rules (meta.json "rules"):
1. Markets: eight, each traded through its front CME future: EUR/USD by 6E=F,
   GBP/USD by 6B=F, USD/JPY by 6J=F, USD/CAD by 6C=F, AUD/USD by 6A=F, USD/CHF
   by 6S=F, NZD/USD by 6N=F and gold in dollars (XAU/USD) by GC=F.
2. Signal, on daily bars: for each market build the price as the paper quotes
   it. This is the futures close for EUR, GBP, AUD, NZD and gold, and 1 divided
   by the futures close for USD/JPY, USD/CAD and USD/CHF. On that price compute
   exponential moving averages of 12 and 26 sessions (smoothing factor 2/(N+1),
   recursive, over all history up to and including the decision date). A market
   takes no position until it has at least 78 closes (our choice).
3. Position in the quoted market: long when the 12-session average is above the
   26-session average, short when it is below, flat only if they are exactly
   equal. The position is reversed when the averages cross and is otherwise held
   (long and short with stop-and-reverse is our choice). For the three mirrored
   markets the futures position has the opposite sign: long USD/JPY means short
   6J=F, and likewise for 6C=F and 6S=F.
4. Sizing (our choice): each of the eight markets gets a notional weight of 1/8
   of NAV with the sign from the previous rule, so gross exposure is at most 1.
5. Timing (our choice): the signal is checked at every daily close and trades
   fill at the next session's close. Targets are sent on the first decision and
   on any day when at least one market's signal differs from the previous
   session's, which resets all eight weights to 1/8; on other days nothing
   changes. No stop-loss, profit target or other filter is used.

Implementation notes
* expanding = True, so the recursive averages use all history up to the decision
  date (ewm with adjust=False, seeded with the first close).
* The averages and the count of 78 closes use each market's non-missing closes.
  A market with no price on the decision date keeps its last computed signal.
* The previous session's signals are recomputed from the prices without the last
  row. The first decision is recognised by there being no holdings.
* Prices are back-adjusted futures settlement prices, as provided by the engine.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_SPAN = 12
SLOW_SPAN = 26
MIN_CLOSES = 78
SLICE = 1.0 / 8.0
INVERTED = ("6J=F", "6C=F", "6S=F")  # the paper quotes these the other way round


class Strategy(BaseStrategy):
    universe = ["6E=F", "6B=F", "6J=F", "6C=F", "6A=F", "6S=F", "6N=F", "GC=F"]
    rebalance = "D"
    lookback = MIN_CLOSES
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today = self._positions(prices)
        if ctx.holdings and today == self._positions(prices.iloc[:-1]):
            return None
        return {ticker: SLICE * position for ticker, position in today.items()}

    def _positions(self, prices: pd.DataFrame) -> dict[str, float]:
        """Futures position (+1, -1 or 0) of each market at the last row of ``prices``."""
        positions: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].dropna()
            if len(closes) < MIN_CLOSES:
                positions[ticker] = 0.0
                continue
            inverted = ticker in INVERTED
            quoted = 1.0 / closes if inverted else closes
            fast = quoted.ewm(span=FAST_SPAN, adjust=False).mean().iloc[-1]
            slow = quoted.ewm(span=SLOW_SPAN, adjust=False).mean().iloc[-1]
            direction = float(np.sign(fast - slow))
            positions[ticker] = -direction if inverted else direction
        return positions
