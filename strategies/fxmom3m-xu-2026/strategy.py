"""Developed-currency 3-month momentum, long-short (G10).

Paper: Xu, Q. L., Kozhan, R. and Taylor, M. (2026), "Prospect Theory and Currency
Returns: Empirical Evidence", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109026103469

Rules (meta.json "rules"):
1. Universe: EUR, GBP, JPY, CHF, AUD, NZD, CAD, NOK and SEK against the US
   dollar. Express every currency as US dollars per unit of foreign currency, so
   a rise means the foreign currency gained (use 1/price for USD_JPY, USD_CHF,
   USD_CAD, USD_NOK and USD_SEK).
2. On the last session of each month, take each currency's month-end spot price
   for the current month and the three months before it. Compute the three simple
   monthly spot returns, including the month just ending, and add them up. This
   sum is the momentum signal. Interest-rate differentials are not part of the
   signal.
3. Rank the nine currencies by the signal. Following the paper's sort into five
   portfolios, the top group is the two currencies with the highest signal and
   the bottom group is the two with the lowest (group size with nine currencies
   is our choice).
4. Go long each of the two top currencies with a weight of +50% of NAV and short
   each of the two bottom currencies with -50% (equal weights are our choice).
   The other five have zero weight. For pairs quoted as USD_XXX, flip the sign of
   the pair weight, so that long the foreign currency means short the pair.
5. Hold for one month and rebalance to the new ranking at the next month-end.
   There are no filters, stops or volatility scaling.

Implementation notes
* A month-end price is the last available observation of each calendar month in
  the window, up to and including the decision date. At the engine's forced first
  decision, which is not a month-end, the latest price stands in for the current
  month-end.
* With fewer than four month-end values, nothing is held.
* A currency with a missing value among its four month-end prices is left out of
  that month's ranking. If fewer than four currencies can be ranked (two long and
  two short cannot be formed), nothing is held.
* Currencies form one ranking from highest to lowest signal. Exact ties keep the
  order of the universe list.
* Gross exposure is 2.0 when positions are held.
* lookback = 130 weekdays (about six months) always contains the four month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_MONTHS = 3
GROUP_SIZE = 2
POSITION = 0.50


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
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices[self.universe].groupby(prices.index.to_period("M")).last()
        if len(month_end) < RETURN_MONTHS + 1:
            return {}
        recent = month_end.iloc[-(RETURN_MONTHS + 1):]

        signal: dict[str, float] = {}
        for pair in self.universe:
            spot = recent[pair].to_numpy(dtype=float)
            if pair.startswith("USD_"):
                spot = 1.0 / spot  # US dollars per unit of foreign currency
            total = float(np.sum(spot[1:] / spot[:-1] - 1.0))
            if np.isfinite(total):
                signal[pair] = total

        if len(signal) < 2 * GROUP_SIZE:
            return {}

        # sorted() is stable, so exact ties keep the universe order
        ranked = sorted(signal, key=lambda pair: -signal[pair])
        sides = {pair: POSITION for pair in ranked[:GROUP_SIZE]}
        sides.update({pair: -POSITION for pair in ranked[-GROUP_SIZE:]})

        # a long position in the foreign currency is a short position in a USD_XXX pair
        return {pair: (-side if pair.startswith("USD_") else side) for pair, side in sides.items()}
