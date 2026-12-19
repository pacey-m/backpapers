"""MACD signal-line crossover, long-short, on major cryptocurrencies.

Paper: Tharavanij, P., Siraprapasiri, V. and Rajchamaha, K. (2015),
"Performance of technical trading rules: evidence from Southeast Asian stock
markets", SpringerPlus 4:552. doi:10.1186/s40064-015-1334-7
(The paper tests stock indices; this entry transfers its MACD rule to crypto.)

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, LTC-USD on the 24/7 UTC daily calendar. Decide
   every day (D) using the daily close.
2. For each coin compute EMA(close,12) and EMA(close,26) with smoothing
   alpha = 2/(N+1), seeded with the simple average of the first N closes.
   MACD = EMA12 - EMA26.
3. Compute the signal line as EMA(MACD,9), seeded with the simple average of
   the first 9 MACD values. Histogram = MACD - signal.
4. Position state: long (+1) after MACD crosses above its signal line, short
   (-1) after it crosses below. Hold the state until the opposite crossover.
   This is equivalent to the sign of the histogram, so use sign(histogram)
   with 0 mapped to the previous state.
5. Coins without enough history to compute the signal (fewer than 35 days)
   are flat (weight 0).
6. Target weight per coin = state / 3 (equal weight over the three coins),
   giving a gross exposure of at most 1. Any coin that is flat leaves its
   slice in cash.
7. Trades execute at the next session's close under the engine's standard
   rule. No stops, no leverage.

Implementation notes
* The EMAs are computed recursively over the whole window passed in
  (lookback = 400 days), seeded with the SMA of the first N values of that
  window. With alpha = 2/27 the seed's influence after ~370 recursive steps is
  negligible (< 1e-12), so the values match a full-history computation. The
  extraction notes suggested about 700 days; 400 gives the same values while
  delaying the backtest start less. Because ETH-USD data begins 2017-11-09, the
  backtest starts late (about December 2018) under the engine's "Late start"
  rule rather than in January 2018.
* EMA26 needs 26 closes and the signal line needs 9 MACD values, so the first
  histogram value exists at the 34th close; per rule 5 a coin with fewer than
  35 closes is flat.
* "0 mapped to the previous state": if the latest histogram is exactly 0, the
  state is the sign of the most recent non-zero histogram value; if every value
  is 0 the coin is flat.
* The full target weights are sent every day; the engine only trades the
  difference from drifted holdings (small rebalancing trades back to 1/3).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FAST = 12
SLOW = 26
SIGNAL = 9
MIN_HISTORY = 35
SLICE = 1.0 / 3.0


def _ema(values: np.ndarray, n: int) -> np.ndarray:
    """EMA with alpha = 2/(n+1), seeded with the SMA of the first n values.

    Entries before index n-1 are NaN.
    """
    out = np.full(len(values), np.nan)
    if len(values) < n:
        return out
    alpha = 2.0 / (n + 1.0)
    prev = float(np.mean(values[:n]))
    out[n - 1] = prev
    for i in range(n, len(values)):
        prev = alpha * float(values[i]) + (1.0 - alpha) * prev
        out[i] = prev
    return out


def _state(close: np.ndarray) -> float:
    """+1 / -1 from the sign of the MACD histogram (0 kept as previous state)."""
    if len(close) < MIN_HISTORY:
        return 0.0
    macd = _ema(close, FAST) - _ema(close, SLOW)
    macd_valid = macd[SLOW - 1:]
    signal = _ema(macd_valid, SIGNAL)
    hist = (macd_valid - signal)[SIGNAL - 1:]
    nonzero = hist[np.isfinite(hist) & (hist != 0.0)]
    if len(nonzero) == 0:
        return 0.0
    return 1.0 if nonzero[-1] > 0.0 else -1.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "D"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            close = prices[t].dropna().to_numpy(dtype=float)
            out[t] = float(_state(close) * SLICE)
        return out
