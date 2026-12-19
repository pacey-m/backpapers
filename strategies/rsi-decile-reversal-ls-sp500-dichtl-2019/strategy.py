"""Cross-sectional 14-day RSI reversal, long-short on S&P 500 stocks.

Paper: Dichtl, H. (2019), "Investing in the S&P 500 index: Can anything beat
the buy-and-hold strategy?", Review of Financial Economics.
doi:10.1002/rfe.1078 (adapted: the paper times the index; this is a
cross-sectional stock version).

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date, using the adjusted
   daily closes supplied for that date.
2. Decision date: the last session of each week. Trades execute at the next
   session's close.
3. For each stock with at least 15 closes of history and no missing values in
   the last 15 closes, compute the 14-day RSI with Wilder smoothing. Take daily
   changes over the history window; seed the average gain and average loss
   with the simple mean of the first 14 changes, then smooth recursively with
   avg = (avg*13 + current)/14. RSI = 100 - 100/(1+avg_gain/avg_loss). If
   avg_loss is 0, RSI = 100.
4. Rank stocks by RSI. Long the lowest 10% (decile) of stocks by RSI and short
   the highest 10%, with at least 10 stocks per side.
5. Weights: equal within each side, +0.5 total on the long side and -0.5 total
   on the short side, so gross exposure is 1.0 and net exposure is 0.
6. All positions are replaced by the new targets at each weekly rebalance.
   No stops.

Implementation notes
* History window: the last 60 closes (lookback = 60). For each stock the RSI
  uses the trailing run of consecutive non-missing closes inside that window
  (so a gap older than the last 15 closes simply shortens the history). Stocks
  with fewer than 15 such closes are skipped.
* Decile size is floor(0.1 * N) over the N stocks with a valid RSI. If that is
  below 10 (fewer than 100 valid stocks), the strategy holds nothing.
* Ties in RSI are broken by ticker (alphabetical) for determinism.
* Stocks not among the new targets get weight 0 (closed at the rebalance).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 60
RSI_PERIOD = 14
MIN_CLOSES = RSI_PERIOD + 1
DECILE = 0.10
MIN_PER_SIDE = 10
SIDE_WEIGHT = 0.5


def _wilder_rsi(closes: np.ndarray) -> float:
    """14-day Wilder RSI of a 1-D array of closes (length >= 15, no NaN)."""
    changes = np.diff(closes)
    gains = np.where(changes > 0.0, changes, 0.0)
    losses = np.where(changes < 0.0, -changes, 0.0)
    avg_gain = float(gains[:RSI_PERIOD].mean())
    avg_loss = float(losses[:RSI_PERIOD].mean())
    for g, l in zip(gains[RSI_PERIOD:], losses[RSI_PERIOD:]):
        avg_gain = (avg_gain * (RSI_PERIOD - 1) + float(g)) / RSI_PERIOD
        avg_loss = (avg_loss * (RSI_PERIOD - 1) + float(l)) / RSI_PERIOD
    if avg_loss == 0.0:
        return 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = HISTORY

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-HISTORY:]
        values = window.to_numpy(dtype=float)
        rsi: dict[str, float] = {}
        for j, ticker in enumerate(window.columns):
            col = values[:, j]
            missing = np.flatnonzero(~np.isfinite(col) | (col <= 0.0))
            start = int(missing[-1]) + 1 if missing.size else 0
            tail = col[start:]
            if tail.size < MIN_CLOSES:
                continue
            value = _wilder_rsi(tail)
            if math.isfinite(value):
                rsi[str(ticker)] = value

        n_side = int(math.floor(DECILE * len(rsi)))
        if n_side < MIN_PER_SIDE:
            return {}

        ranked = sorted(rsi.items(), key=lambda kv: (kv[1], kv[0]))
        longs = [t for t, _ in ranked[:n_side]]
        shorts = [t for t, _ in ranked[-n_side:]]
        w = SIDE_WEIGHT / n_side
        out = {t: float(w) for t in longs}
        out.update({t: float(-w) for t in shorts})
        return out
