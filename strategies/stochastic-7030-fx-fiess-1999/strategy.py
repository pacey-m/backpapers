"""Stochastic 70/30 overbought-oversold rule on the euro and yen.

Paper: Fiess, N. M. and MacDonald, R. R. (1999), "Technical Analysis in the
Foreign Exchange Market: A Cointegration-Based Approach", Multinational Finance
Journal 3(3), 147-172. doi:10.17578/3-3-1

Rules (meta.json "rules"):
1. For each of the euro future (6E=F) and the yen future (6J=F), express prices
   as foreign currency per US dollar: close = 1 / futures close, high = 1 /
   futures low, low = 1 / futures high, using each day's own values.
2. Each day compute %K = 100 x (close - lowest low) / (highest high - lowest
   low) on these inverted prices, where the highest high and lowest low cover
   the last 14 sessions including today. %K is used unsmoothed. If the range is
   zero, the day gives no signal.
3. If %K is below 30, take a long position in the US dollar against that
   currency, which means a short position in its future.
4. If %K is above 70, take a short position in the US dollar against that
   currency, which means a long position in its future.
5. If %K is between 30 and 70 inclusive, keep the position set by the most
   recent signal, so the position only reverses on the opposite signal and there
   is no neutral exit. Before a market's first signal it stays in cash (our
   choice).
6. Each market gets a notional exposure of 50% of NAV, long or short (our choice
   of equal weighting), so gross exposure is at most 100%.

Implementation notes
* The strategy is stateless: on each decision date %K is computed over all
  history (expanding = True) and the most recent day with %K < 30 or %K > 70
  sets the side, separately per market.
* A %K value needs high, low and close on each of the last 14 sessions;
  otherwise that day gives no signal. %K is not clipped if the settlement price
  falls outside the day's high-low range.
* The 50% exposure is set when a position is opened or reversed. While the side
  is unchanged the position is kept (None), so it drifts with its price and is
  not rebalanced every day.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 14
LOWER = 30.0
UPPER = 70.0
SLICE = 0.50


class Strategy(BaseStrategy):
    universe = ["6E=F", "6J=F"]
    rebalance = "D"
    lookback = WINDOW
    expanding = True
    fields = ["high", "low"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        targets: dict[str, float | None] = {}
        for ticker in self.universe:
            target = self._target(prices[ticker], ctx.bars["high"][ticker], ctx.bars["low"][ticker])
            held = ctx.holdings.get(ticker, 0.0)
            same_side = (target > 0.0) == (held > 0.0) and (target < 0.0) == (held < 0.0)
            targets[ticker] = None if same_side else target
        if all(weight is None for weight in targets.values()):
            return None
        return targets

    def _target(self, close: pd.Series, high: pd.Series, low: pd.Series) -> float:
        """Future weight set by the latest signal (0.0 before the first one)."""
        valid = close.notna() & high.notna() & low.notna()
        # Foreign currency per US dollar: the day's high and low swap places.
        inv_close = (1.0 / close).where(valid)
        inv_high = (1.0 / low).where(valid)
        inv_low = (1.0 / high).where(valid)

        highest = inv_high.rolling(WINDOW).max()
        lowest = inv_low.rolling(WINDOW).min()
        span = highest - lowest
        k = 100.0 * (inv_close - lowest) / span.where(span > 0.0)

        signals = k[(k < LOWER) | (k > UPPER)]
        if signals.empty:
            return 0.0
        # %K < 30: long dollar (short the future); %K > 70: short dollar (long the future).
        return -SLICE if signals.iloc[-1] < LOWER else SLICE
