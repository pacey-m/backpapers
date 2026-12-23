"""Price momentum winners-minus-losers (Australian momentum study applied to S&P 500).

Paper: Phua, V., Chan, H., Faff, R. W. and Hudson, R. S. (2010), "The influence
of time, seasonality and market state on momentum: insights from the Australian
stock market", Applied Financial Economics. doi:10.1080/09603107.2010.510463

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes.
2. Decision on the last session of each month. For each stock with full history,
   compute the formation return as close at t-21 sessions divided by close at
   t-147 sessions, minus 1. This is a 6-month return that skips the latest month.
3. Rank stocks by this return. Go long the top decile and short the bottom decile.
4. Weights: long leg equal-weighted, total +0.7 of NAV; short leg equal-weighted,
   total -0.3 of NAV (asymmetric because the paper finds winners drive the
   profits). Gross exposure is 1.0, net long 0.4.
5. Hold until the next month-end rebalance, then recompute all weights. Stocks
   with missing data in the window are excluded.

Implementation notes
* t is the last row of ``prices``; close at t-21 is ``iloc[-22]`` and close at
  t-147 is ``iloc[-148]``. The "window" is the last 148 rows (t-147 .. t): a
  stock with any NaN there is excluded (simplest reading of "full history" and
  "missing data in the window").
* Decile size = floor(n / 10), at least 1, where n is the number of eligible
  stocks. If the two legs would overlap (fewer than 2 eligible stocks) the
  portfolio is flat.
* Ties are broken deterministically by (return, ticker).
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close as t.
* lookback = 160 sessions comfortably holds the 148 rows needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21          # sessions skipped (t-21)
FORMATION = 147    # formation start (t-147)
DECILE = 10
LONG_TOTAL = 0.7
SHORT_TOTAL = 0.3


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 160

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rows = FORMATION + 1
        if len(prices) < rows:
            return {}
        window = prices.iloc[-rows:]
        valid = window.columns[window.notna().all().to_numpy()]
        if len(valid) == 0:
            return {}
        start = window.iloc[0][valid].astype(float)
        end = window.iloc[-(SKIP + 1)][valid].astype(float)
        ret = end / start - 1.0
        ret = ret[np.isfinite(ret.to_numpy()) & (start.to_numpy() > 0)]

        n = len(ret)
        k = max(1, n // DECILE)
        if 2 * k > n:
            return {}

        ranked = sorted(zip(ret.to_numpy().tolist(), [str(t) for t in ret.index]))
        losers = [t for _, t in ranked[:k]]
        winners = [t for _, t in ranked[-k:]]

        out: dict[str, float] = {}
        for t in winners:
            out[t] = LONG_TOTAL / k
        for t in losers:
            out[t] = -SHORT_TOTAL / k
        return out
