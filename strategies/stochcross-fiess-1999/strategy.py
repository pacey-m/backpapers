"""Stochastic %K/%D crossover on the dollar against the euro and yen.

Paper: Fiess, N. M. and MacDonald, R. R. (1999), "Technical Analysis in the
Foreign Exchange Market: A Cointegration-Based Approach", Multinational Finance
Journal 3(3), 147-172. doi:10.17578/3-3-1

Rules (meta.json "rules"):
1. Markets: the dollar against the euro (6E=F) and against the yen (6J=F), each
   treated separately. Turn each future into a foreign-currency-per-dollar
   series: close = 1 / futures close, high = 1 / futures low,
   low = 1 / futures high.
2. At each daily close, compute %K = 100 * (C - Lmin) / (Hmax - Lmin), where C
   is today's inverted close, Hmax is the highest inverted high and Lmin the
   lowest inverted low of the 14 sessions ending today. If Hmax equals Lmin,
   keep the previous %K (our choice).
3. Compute %D as the simple average of the last 3 values of %K, today's
   included.
4. Signal for each currency: if %K is above %D, be long the dollar; if %K is
   below %D, be short the dollar. If they are exactly equal, keep the previous
   position (our choice). There is no neutral state, threshold, filter or stop.
5. Each currency gets a notional position of 50% of NAV (our choice): long the
   dollar is a weight of -0.5 in the future, short the dollar is +0.5. New
   target weights are issued only when at least one currency's signal changes;
   otherwise return no change (our choice).

Implementation notes
* The position is the sign of the most recent non-zero %K - %D, derived from the
  whole price history (expanding = True), so no state is kept between calls.
* %K and %D count as equal when they differ by no more than 1e-9.
* %K is not clipped if a settlement falls outside the day's high-low range.
* A day with a missing high, low or close is left out of that market's series
  (the 14- and 3-session windows count the remaining days) and the previous
  position is kept.
* A change is a difference from the previous session's position. With nothing
  held (the first decision), the weights of both currencies are issued.
* lookback = 17 sessions: 16 give the first %D, plus one for the previous
  session's position.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

K_WINDOW = 14
D_WINDOW = 3
NOTIONAL = 0.5
TIE_TOLERANCE = 1e-9


def dollar_position(close: pd.Series, high: pd.Series, low: pd.Series) -> pd.Series:
    """+1 = long the dollar, -1 = short, 0 = no signal yet; one value per session."""
    valid = close.notna() & high.notna() & low.notna()
    # Foreign currency per dollar: inverting swaps the day's high and low.
    inv_close = 1.0 / close[valid]
    inv_high = 1.0 / low[valid]
    inv_low = 1.0 / high[valid]

    highest = inv_high.rolling(K_WINDOW).max()
    lowest = inv_low.rolling(K_WINDOW).min()
    spread = highest - lowest
    percent_k = (100.0 * (inv_close - lowest) / spread.where(spread > 0.0)).ffill()
    percent_d = percent_k.rolling(D_WINDOW).mean()

    gap = percent_k - percent_d
    signal = np.sign(gap).where(gap.abs() > TIE_TOLERANCE)
    return signal.reindex(close.index).ffill().fillna(0.0)


class Strategy(BaseStrategy):
    universe = ["6E=F", "6J=F"]
    rebalance = "D"
    lookback = 17
    expanding = True
    fields = ["high", "low"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        targets: dict[str, float] = {}
        changed = False
        for ticker in self.universe:
            position = dollar_position(
                prices[ticker], ctx.bars["high"][ticker], ctx.bars["low"][ticker]
            )
            today = float(position.iloc[-1])
            changed = changed or today != float(position.iloc[-2])
            # Long the dollar means short the future.
            targets[ticker] = -NOTIONAL * today if today != 0.0 else 0.0

        if ctx.holdings and not changed:
            return None
        return targets
