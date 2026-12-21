"""Fund-flow momentum: cross-sectional 12-1 stock momentum, long-short.

Paper: Vayanos, D. and Woolley, P. (2013), "An Institutional Theory of Momentum
and Reversal", Review of Financial Studies 26(5), 1087-1145.
doi:10.1093/rfs/hht014

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes.
2. Decision date: the last session of each month.
3. Signal: for each stock, the return from 252 sessions ago to 21 sessions ago,
   which skips the most recent month. Drop stocks with missing prices in that
   window.
4. Rank the stocks by signal. Go long the top 20% (quintile) with equal weights
   summing to +0.5. Go short the bottom 20% with equal weights summing to -0.5.
5. Gross exposure is 1.0 and net exposure is 0. Hold until the next month-end
   and then recompute all weights.

Implementation notes
* Lookbacks count rows (sessions), not calendar dates. The last row is the
  decision date t, so "252 sessions ago" is row -253 and "21 sessions ago" is
  row -22. Signal = close[-22] / close[-253] - 1.
* "Missing prices in that window": a stock is dropped if any close from row
  -253 to row -22 (inclusive) is NaN or non-positive.
* Quintile size is floor(N / 5) stocks per leg, where N is the number of stocks
  with a valid signal.
* Following the extraction notes: if fewer than 50 stocks have a valid signal
  (or the window is shorter than 253 rows), hold no position.
* Ties in the signal are broken deterministically by ticker (stable sort of
  the ticker-sorted series).
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close as t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

START_LAG = 252      # sessions ago where the formation window starts
SKIP = 21            # most recent sessions skipped
QUINTILE = 0.20
LEG_WEIGHT = 0.5
MIN_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < START_LAG + 1:
            return {}
        window = prices.iloc[-(START_LAG + 1):-SKIP]
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] < MIN_STOCKS:
            return {}

        signal = (window.iloc[-1] / window.iloc[0] - 1.0)
        signal = signal[np.isfinite(signal.to_numpy(dtype=float))]
        n = len(signal)
        if n < MIN_STOCKS:
            return {}
        n_leg = int(n * QUINTILE)
        if n_leg < 1:
            return {}

        ranked = signal.sort_index().sort_values(kind="mergesort")
        losers = ranked.index[:n_leg]
        winners = ranked.index[-n_leg:]

        w_long = LEG_WEIGHT / n_leg
        w_short = -LEG_WEIGHT / n_leg
        out: dict[str, float] = {str(t): float(w_long) for t in winners}
        for t in losers:
            out[str(t)] = float(w_short)
        return out
