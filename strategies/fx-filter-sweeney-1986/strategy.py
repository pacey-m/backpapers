"""Foreign exchange filter rule (1%, long the foreign currency or in dollars).

Paper: Sweeney, R. J. (1986), "Beating the Foreign Exchange Market",
The Journal of Finance. doi:10.1111/j.1540-6261.1986.tb04497.x

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, USD_JPY, USD_CHF, USD_CAD and USD_SEK. For each
   pair define P as the dollar price of the foreign currency: the pair's close
   for EUR_USD and GBP_USD, and 1 divided by the pair's close for USD_JPY,
   USD_CHF, USD_CAD and USD_SEK.
2. On every weekday, work out each currency's state by running a 1% filter
   forward through its last 500 daily closes, up to and including the decision
   date (or all available closes if there are fewer).
3. Start the filter in the 'out' state, with the running low set to the first P
   in that window.
4. While 'out': update the running low to the lower of itself and today's P. If
   P is at or above the running low times 1.01, switch to 'long' and set the
   running high to today's P.
5. While 'long': update the running high to the higher of itself and today's P.
   If P is at or below the running high times 0.99, switch to 'out' and set the
   running low to today's P.
6. The state after processing the decision date's close is the signal. A 'long'
   currency gets one sixth of NAV in that foreign currency: weight +1/6 on
   EUR_USD or GBP_USD, or -1/6 on USD_JPY, USD_CHF, USD_CAD or USD_SEK. An
   'out' currency gets weight 0 (that slice stays in dollars). No currency is
   ever held short against the dollar.
7. Trade only when a signal changes: if every pair's desired position (held or
   not held) matches the current position, return no change. Otherwise return
   the full set of target weights.
8. Each currency is expected to be out roughly half of the time.

Implementation notes
* Each pair's filter uses its own non-missing closes within the window. A pair
  with no closes is treated as 'out'.
* The current position is read from ctx.holdings: a pair is held if its weight
  is non-zero. Drift in weights alone never triggers a trade. When any signal
  differs from the holdings, all six pairs are sent their target weights.
* Rule 8 describes the expected behaviour and imposes no constraint.
* The signal uses spot rates only; carry is not added to P.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FILTER = 0.01
WINDOW = 500
SLICE = 1.0 / 6.0
USD_BASE_PAIRS = ("USD_JPY", "USD_CHF", "USD_CAD", "USD_SEK")


def filter_is_long(p: np.ndarray) -> bool:
    """Run the filter through ``p`` (dollar prices) and return the final state."""
    if len(p) == 0:
        return False
    is_long = False
    low = p[0]
    high = p[0]
    for price in p:
        if is_long:
            high = max(high, price)
            if price <= high * (1.0 - FILTER):
                is_long = False
                low = price
        else:
            low = min(low, price)
            if price >= low * (1.0 + FILTER):
                is_long = True
                high = price
    return is_long


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "USD_JPY", "USD_CHF", "USD_CAD", "USD_SEK"]
    rebalance = "D"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        targets: dict[str, float] = {}
        changed = False
        for pair in self.universe:
            close = prices[pair].dropna().to_numpy(dtype=float)[-WINDOW:]
            inverted = pair in USD_BASE_PAIRS
            dollar_price = 1.0 / close if inverted else close
            is_long = filter_is_long(dollar_price)
            if is_long:
                targets[pair] = -SLICE if inverted else SLICE
            else:
                targets[pair] = 0.0
            if is_long != (ctx.holdings.get(pair, 0.0) != 0.0):
                changed = True
        return targets if changed else None
