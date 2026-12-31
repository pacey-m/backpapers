"""Daily MACD long/short on G10 currency pairs.

Paper: Biondo, A. E., Pluchino, A., Rapisarda, A. and Helbing, D. (2013), "Are
Random Trading Strategies More Successful than Technical Ones?", PLoS ONE.
doi:10.1371/journal.pone.0068344

Rules (meta.json "rules"):
1. Trade six currency pairs: EUR_USD, GBP_USD, USD_JPY, AUD_USD, USD_CAD and
   USD_CHF, using daily closes, with each pair's signal computed on its own
   prices (our choice of market and pairs).
2. For each pair, compute a 12-session and a 26-session exponential moving
   average of the close, each with smoothing weight 2/(x+1) and the recursion
   EMA_t = EMA_(t-1) + w*(close_t - EMA_(t-1)), seeded with the simple average of
   the first x closes in the available history. MACD is the 12-session average
   minus the 26-session average.
3. Compute the signal line as the 9-session exponential moving average of the
   MACD series, with the same recursion (weight 2/10), seeded with the simple
   average of the first 9 MACD values.
4. On each day, take a long position in the pair if MACD minus the signal line
   is above zero and a short position if it is below zero. If it is exactly zero,
   hold no position in that pair (our choice).
5. Re-evaluate every weekday session. Each pair gets a weight of +1/6 or -1/6 of
   NAV, so gross exposure is at most 1 (our choice of sizing).

Implementation notes
* "Available history" is the price window passed in (at most lookback = 700
  sessions), so the averages are re-seeded at the start of that window on every
  call. After several hundred sessions the seed has a negligible effect.
* Missing values are dropped for each pair separately.
* MACD starts at the 26th close and the signal line at the 9th MACD value, so a
  pair with fewer than 34 closes gets weight 0.
* A long position is a positive weight on the pair as quoted (for USD_JPY,
  USD_CAD and USD_CHF that is long the US dollar).
* The full target weights are returned on every session. A flat pair's 1/6 is
  not reallocated to the others.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_SPAN = 12
SLOW_SPAN = 26
SIGNAL_SPAN = 9
MIN_CLOSES = SLOW_SPAN + SIGNAL_SPAN - 1
SLICE = 1.0 / 6.0


def _ema(values: np.ndarray, span: int) -> np.ndarray:
    """EMA seeded with the mean of the first ``span`` values.

    The first element of the result belongs to ``values[span - 1]``.
    """
    weight = 2.0 / (span + 1)
    level = float(values[:span].mean())
    out = [level]
    for value in values[span:].tolist():
        level += weight * (value - level)
        out.append(level)
    return np.array(out)


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "USD_JPY", "AUD_USD", "USD_CAD", "USD_CHF"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for pair in self.universe:
            closes = prices[pair].dropna().to_numpy(dtype=float)
            if len(closes) < MIN_CLOSES:
                target[pair] = 0.0
                continue
            fast = _ema(closes, FAST_SPAN)
            slow = _ema(closes, SLOW_SPAN)
            # Align both averages on the sessions where the slow one is defined.
            macd = fast[SLOW_SPAN - FAST_SPAN:] - slow
            signal = _ema(macd, SIGNAL_SPAN)
            gap = float(macd[-1] - signal[-1])
            if gap > 0.0:
                target[pair] = SLICE
            elif gap < 0.0:
                target[pair] = -SLICE
            else:
                target[pair] = 0.0
        return target
