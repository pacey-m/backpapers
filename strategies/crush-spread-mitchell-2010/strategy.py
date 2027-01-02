"""Soybean crush spread reversion to the 5-day average.

Paper: Mitchell, J. B. (2010), "Soybean Futures Crush Spread Arbitrage: Trading
Strategies and Market Efficiency", Journal of Risk and Financial Management 3,
63-96. doi:10.3390/jrfm3010063

Rules (meta.json "rules"):
1. Trade the crush spread from one contract each of soybean meal (ZM=F), soybean
   oil (ZL=F) and soybeans (ZS=F), a 1:1:1 contract ratio: a long spread is long
   meal and oil and short soybeans. Contract dollar values are fixed at those of
   the paper's worked example (our choice, because back-adjusted prices are not
   true price levels): meal 22,000 (100 tons at 220), oil 15,000 (60,000 lb at
   25 cents), soybeans 35,500 (5,000 bu at 7.10 dollars).
2. Each day t, for each leg compute A = the mean of its closes over the previous
   5 sessions (t-5 to t-1, today excluded) and x = 1 - A / close_t. The spread's
   dollar deviation from its 5-day average is
   D = 22000*x(ZM) + 15000*x(ZL) - 35500*x(ZS) (the fixed-value form is our
   choice).
3. When flat, if D > +200, sell the spread: short meal and oil, long soybeans.
   The $200 opening limit is our choice among the limits the paper tests.
4. When flat, if D < -200, buy the spread: long meal and oil, short soybeans.
5. Close a short spread on the first day on which D < 0, and close a long spread
   on the first day on which D > 0 (a closing limit of zero, our choice among the
   limits the paper tests). There is no stop-loss and no maximum holding period.
6. Only one spread trade is open at a time. While a trade is open and its exit
   has not triggered, make no change. On an exit day, if D is also beyond the
   opposite opening limit (D < -200 after a short, D > +200 after a long), switch
   straight into the opposite trade (our choice).
7. Size each trade at 100% gross notional (our choice), split in proportion to
   the fixed contract values: meal 22/72.5, oil 15/72.5, soybeans 35.5/72.5,
   with the signs of the trade. Weights are set at entry and not adjusted while
   the trade is open; when flat all weights are zero.

Implementation notes
* lookback = 6 sessions: the 5 previous closes and today's. If any of these
  closes is missing (or not positive) on any leg, nothing is changed.
* x uses only ratios of closes, so it does not depend on the back-adjustment
  level.
* The open trade is read from the current position: meal weight positive = long
  spread, negative = short spread, none = flat.
* All comparisons are strict. Signals are checked on daily closes only.
* "No change" (an open trade without an exit, or flat without an entry) returns
  None, so weights drift and nothing is traded.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MEAL, OIL, BEANS = "ZM=F", "ZL=F", "ZS=F"
LEGS = [MEAL, OIL, BEANS]

# Fixed contract values in dollars, signed as in a long spread.
LONG_SPREAD_VALUES = {MEAL: 22000.0, OIL: 15000.0, BEANS: -35500.0}
TOTAL_VALUE = 72500.0

AVERAGE_SESSIONS = 5
OPEN_LIMIT = 200.0
CLOSE_LIMIT = 0.0
GROSS = 1.0

LONG, FLAT, SHORT = 1, 0, -1


class Strategy(BaseStrategy):
    universe = ["ZM=F", "ZL=F", "ZS=F"]
    rebalance = "D"
    lookback = AVERAGE_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < AVERAGE_SESSIONS + 1:
            return None
        closes = prices[LEGS].iloc[-(AVERAGE_SESSIONS + 1):].to_numpy(dtype=float)
        if not np.all(np.isfinite(closes)) or np.any(closes <= 0.0):
            return None

        x = 1.0 - closes[:-1].mean(axis=0) / closes[-1]
        deviation = float(sum(LONG_SPREAD_VALUES[leg] * x[i] for i, leg in enumerate(LEGS)))

        meal_weight = ctx.holdings.get(MEAL, 0.0)
        position = LONG if meal_weight > 0.0 else SHORT if meal_weight < 0.0 else FLAT

        if position == SHORT and not deviation < -CLOSE_LIMIT:
            return None
        if position == LONG and not deviation > CLOSE_LIMIT:
            return None

        # Flat, or an exit has triggered: see whether a new trade opens today.
        if deviation > OPEN_LIMIT:
            target = SHORT
        elif deviation < -OPEN_LIMIT:
            target = LONG
        else:
            target = FLAT

        if position == FLAT and target == FLAT:
            return None
        return {leg: float(target * GROSS * LONG_SPREAD_VALUES[leg] / TOTAL_VALUE) for leg in LEGS}
