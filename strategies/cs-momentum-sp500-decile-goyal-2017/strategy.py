"""Cross-sectional 12-1 momentum deciles in S&P 500 stocks (zero-net).

Paper: Goyal, A. and Jegadeesh, N. (2017), "Cross-Sectional and Time-Series
Tests of Return Predictability: What Is the Difference?", Review of Financial
Studies. doi:10.1093/rfs/hhx131

Rules (meta.json "rules"):
1. Decision date: the last NYSE session of each month. Universe: the S&P 500
   members on that date.
2. For each member with at least 253 sessions of valid closes, compute the
   signal as close[t-21] / close[t-252] - 1, where t is the decision session.
   This is roughly the 12-month return skipping the most recent month. Drop
   members with missing data.
3. Rank the remaining stocks by the signal. The top 10% (rounded to the nearest
   integer, at least 1 stock) are the long leg and the bottom 10% are the short
   leg.
4. Give each long stock weight +1/N_long and each short stock weight
   -1/N_short. This makes the long leg +100% and the short leg -100% of NAV, so
   net exposure is zero and gross exposure is 2.
5. Hold until the next month-end rebalance, when the portfolio is fully
   recomputed. Stocks that leave the index are dropped at the next rebalance.

Implementation notes
* Sessions are rows of ``prices``: t is the last row, t-21 is row -22 and
  t-252 is row -253. "At least 253 sessions of valid closes" is read as: all
  of the last 253 closes are non-NaN (this includes both signal endpoints);
  a non-positive close at t-252 is treated as missing.
* "Rounded to the nearest integer" uses round-half-up (floor(x + 0.5)), not
  Python's banker's rounding.
* Ties in the signal are broken deterministically by ticker name.
* If fewer than 20 stocks qualify (or the window is shorter than 253 rows),
  the strategy holds nothing.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with t = that session.
* Removal of stocks that left the index is handled by the engine at the next
  rebalance.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 253        # rows needed: t back to t-252 inclusive
SKIP = 21            # signal ends at t-21
DECILE = 0.10
MIN_STOCKS = 20


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HISTORY:
            return {}
        window = prices.iloc[-HISTORY:]
        valid = window.notna().all(axis=0)
        start = window.iloc[0]
        end = window.iloc[-(SKIP + 1)]
        valid = valid & (start > 0)
        signal = (end[valid] / start[valid] - 1.0)
        signal = signal[np.isfinite(signal.to_numpy(dtype=float))]

        n = len(signal)
        if n < MIN_STOCKS:
            return {}
        k = max(1, int(math.floor(DECILE * n + 0.5)))

        ranked = sorted(
            ((float(v), str(tk)) for tk, v in signal.items()),
            key=lambda x: (x[0], x[1]),
        )
        shorts = [tk for _, tk in ranked[:k]]
        longs = [tk for _, tk in ranked[-k:]]

        out: dict[str, float] = {}
        for tk in longs:
            out[tk] = 1.0 / len(longs)
        for tk in shorts:
            out[tk] = -1.0 / len(shorts)
        return out
