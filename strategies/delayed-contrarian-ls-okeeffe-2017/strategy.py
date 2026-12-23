"""Delayed medium-term contrarian long-short (winner-loser reversal).

Paper: O'Keeffe, C. and Gallagher, L. A. (2017), "The winner-loser anomaly:
recent evidence from Greece", Applied Economics.
doi:10.1080/00036846.2017.1293786

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using the point-in-time
   index universe.
2. Decide on the last session of each month.
3. For each stock with a full price history over the window, compute the signal
   as close[t-126 sessions] / close[t-378 sessions] - 1. This is a 12-month
   formation return that ends 6 months (126 sessions) before the decision date,
   so the most recent 6 months are skipped.
4. Rank stocks by the signal. Long the lowest quartile (past losers) and short
   the highest quartile (past winners).
5. Weights are equal within each leg: +0.5 divided by the number of longs for
   each long, and -0.5 divided by the number of shorts for each short. Gross
   exposure is 1.0 and net exposure is 0.
6. Replace all positions at each month-end according to the new ranking. There
   are no stops, and no cash is held beyond the net-zero structure.

Implementation notes
* t is the last row of ``prices``; close[t-k] is ``prices.iloc[-1 - k]``, so
  the window needs 379 rows. lookback = 400 sessions.
* "Full price history over the window" is read as: a valid (finite, positive)
  close at both t-126 and t-378, as the extraction notes specify. Stocks
  without both are skipped.
* Each leg holds floor(N / 4) stocks (at least 1), where N is the number of
  stocks with a valid signal. If N < 20 (or the window is too short), no
  positions are held.
* Ties in the signal are broken deterministically by ticker name.
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest close as t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 126          # sessions between the end of formation and t
FORMATION_START = 378  # sessions between the start of formation and t
MIN_STOCKS = 20
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION_START + 1:
            return {}
        end = prices.iloc[-1 - SKIP]
        start = prices.iloc[-1 - FORMATION_START]
        ok = end.notna() & start.notna() & (end > 0) & (start > 0)
        signal = (end[ok] / start[ok] - 1.0)
        signal = signal[np.isfinite(signal.to_numpy(dtype=float))]
        n = len(signal)
        if n < MIN_STOCKS:
            return {}

        ranked = sorted(((float(v), str(k)) for k, v in signal.items()))
        q = max(1, n // 4)
        longs = [k for _, k in ranked[:q]]
        shorts = [k for _, k in ranked[-q:]]

        out: dict[str, float] = {}
        for t in longs:
            out[t] = LEG_GROSS / len(longs)
        for t in shorts:
            out[t] = -LEG_GROSS / len(shorts)
        return out
