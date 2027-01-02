"""Quantile autoregression signals on euro crosses.

Paper: Bošnjak, M., Novák, I. and Vlajčić, D. (2021), "Market Efficiency of Euro
Exchange Rates and Trading Strategies", Naše gospodarstvo / Our Economy 67(2),
10-19. doi:10.2478/ngoe-2021-0008

The paper measures a return pattern; the trading rule is not tested there.

Rules (meta.json "rules"):
1. Trade four pairs, EUR_JPY, EUR_AUD, EUR_SEK and EUR_NOK, and decide every
   weekday. Each pair is handled on its own, using only its own daily returns.
2. On decision date t, compute r = ln(P_t / P_t-1). Find its percentile p among
   all daily log returns of that pair available up to and including t (expanding
   window, at least 250 returns, otherwise flat; our choice), with p = (number
   below r + half the number equal to r) / number of returns. Assign r to the
   nearest of the paper's nine quantiles: k = floor(10p + 0.5), limited to the
   range 1 to 9 (quantile k/10; the nearest-quantile mapping is our choice).
3. EUR_JPY: go short if r < 0 and k is 1 or 2 (continued fall), or if r > 0 and
   k is 6, 7, 8 or 9 (reversal of a rise). Otherwise flat. This pair is never
   held long.
4. EUR_AUD: go long if r > 0 and k is 7, 8 or 9. Otherwise flat, including after
   every fall.
5. EUR_SEK: go long if r > 0 and k is 5, 8 or 9. Otherwise flat, including after
   every fall.
6. EUR_NOK: go long if r < 0 and k is 1, 2 or 3 (rebound after a large fall), or
   if r > 0 and k is 7, 8 or 9 (continued rise). Otherwise flat.
7. Each active position has a weight of 25% of NAV (long +0.25, short -0.25) and
   each inactive pair has 0, so gross exposure is at most 100% (our choice).
8. Every position is meant to last one day: all four signals are recomputed each
   weekday and the new weights replace the old ones, with the engine filling them
   at the next session's close (the daily horizon is the paper's; the execution
   timing is the engine's).

Implementation notes
* expanding = True, so the percentile uses every return since the price history
  begins. lookback = 251 prices give the 250 returns the rule requires.
* Missing prices are dropped before taking returns, so a return after a gap spans
  the gap. A pair with no price on the decision date is flat.
* A zero return (for example a repeated price) counts in the distribution like
  any other return; r = 0 itself gives a flat position.
* k is computed in integer arithmetic, so that values of p on a boundary between
  two quantiles are rounded up exactly, without floating-point error.
* All four weights are returned on every decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_RETURNS = 250
SIZE = 0.25
# pair: (quantiles active after a fall, quantiles active after a rise, position)
SIGNALS: dict[str, tuple[tuple[int, ...], tuple[int, ...], float]] = {
    "EUR_JPY": ((1, 2), (6, 7, 8, 9), -SIZE),
    "EUR_AUD": ((), (7, 8, 9), SIZE),
    "EUR_SEK": ((), (5, 8, 9), SIZE),
    "EUR_NOK": ((1, 2, 3), (7, 8, 9), SIZE),
}


def quantile_bin(returns: np.ndarray) -> int:
    """Nearest of the nine quantiles (1 to 9) for the last value of ``returns``."""
    latest = returns[-1]
    count = len(returns)
    below = int((returns < latest).sum())
    equal = int((returns == latest).sum())
    # floor(10 * (below + equal / 2) / count + 0.5)
    k = (10 * (2 * below + equal) + count) // (2 * count)
    return min(9, max(1, k))


class Strategy(BaseStrategy):
    universe = ["EUR_JPY", "EUR_AUD", "EUR_SEK", "EUR_NOK"]
    rebalance = "D"
    lookback = MIN_RETURNS + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {pair: self._weight(pair, prices[pair]) for pair in self.universe}

    def _weight(self, pair: str, series: pd.Series) -> float:
        values = series.to_numpy(dtype=float)
        if len(values) == 0 or np.isnan(values[-1]):
            return 0.0
        returns = np.diff(np.log(values[~np.isnan(values)]))
        if len(returns) < MIN_RETURNS:
            return 0.0
        latest = returns[-1]
        fall_bins, rise_bins, position = SIGNALS[pair]
        k = quantile_bin(returns)
        active = (latest < 0.0 and k in fall_bins) or (latest > 0.0 and k in rise_bins)
        return position if active else 0.0
