"""G10 currency trend from long-memory persistence (12-month).

Paper: Caporale, G. M., Gil-Alana, L. A. and Plastun, A. (2019), "Long memory
and data frequency in financial markets", Journal of Statistical Computation
and Simulation. doi:10.1080/00949655.2019.1599377

Rules (meta.json "rules"):
1. The universe is nine currency pairs: EUR_USD, GBP_USD, AUD_USD, NZD_USD,
   USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK.
2. Decide on the last session of each month. For each pair, take month-end closes
   as the last available close in each calendar month, up to and including the
   decision date.
3. For each pair, compute the trailing 12-month price return: the current
   month-end close divided by the month-end close 12 months earlier, minus 1.
   This uses the spot price only, not the interest-rate difference.
4. If the return is positive, set the pair's weight to +1/9 (long the base
   currency). If it is negative, set it to -1/9 (short the base currency). If it
   is exactly zero, or the pair has fewer than 13 month-end closes, set it to 0.
5. Gross exposure is therefore at most 1. The slice of a pair with zero weight
   is not redistributed to the others.
6. Hold the positions until the next month-end. The strategy is always long or
   short each pair with available history; there is no separate market exit.

Implementation notes
* The current month-end close is month-end [-1] and the close 12 months earlier
  is month-end [-13]. If either is missing, the pair gets weight 0.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end close.
* lookback = 300 weekdays always covers 13 calendar month-ends.
* The signal ignores carry; the engine still applies rollover to the positions.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_MONTHS = 12
SLICE = 1.0 / 9.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "GBP_USD",
        "AUD_USD",
        "NZD_USD",
        "USD_JPY",
        "USD_CHF",
        "USD_CAD",
        "USD_NOK",
        "USD_SEK",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        targets = {pair: 0.0 for pair in self.universe}
        if len(month_end) <= RETURN_MONTHS:
            return targets

        current = month_end.iloc[-1]
        past = month_end.iloc[-(RETURN_MONTHS + 1)]
        for pair in self.universe:
            change = float(current[pair] / past[pair] - 1.0)
            # A NaN return fails both comparisons and leaves the weight at 0.
            if change > 0.0:
                targets[pair] = SLICE
            elif change < 0.0:
                targets[pair] = -SLICE
        return targets
