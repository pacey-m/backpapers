"""Transitory component of MAX, long-short on S&P 500 stocks.

Paper: Baba Yara, F., Boons, M. and Tamoni, A. (2020), "New and Old Sorts:
Implications for Asset Pricing", Journal of Financial Economics.
doi:10.1016/j.jfineco.2024.103808

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes.
2. At each month-end, compute for every stock the monthly MAX for each of the
   last 12 calendar months (about 21 sessions per block): the largest daily
   simple return in that block. This needs about 252 sessions of history.
3. Persistent component P = mean of the monthly MAX over the 12 blocks,
   including the latest one. Transitory component T = latest month's MAX minus
   the mean of the previous 11 monthly MAX values.
4. Drop stocks with missing prices in the window. Rank the remaining stocks by T.
5. Go long the lowest-T quintile (equal weight, total +1.0) and short the
   highest-T quintile (equal weight, total -1.0). Gross exposure is 2. The
   other three quintiles get weight 0.
6. Hold until the next month-end rebalance, then recompute. Rebalance
   monthly (M).

Implementation notes
* "Months" are 12 blocks of 21 sessions counted backwards from the decision
  date (as the extraction notes specify): 252 daily simple returns, so 253
  closes. lookback = 300 leaves room.
* A stock is kept only if all 253 closes in the window are present and every
  daily return is finite; others are dropped (rule 4).
* P is computed as stated but only T is used for the sort (rule 5 sorts on T).
* Quintile size is floor(n/5). Ties in T are broken by ticker (alphabetical),
  so the result is deterministic.
* Per the extraction notes, if fewer than 50 stocks have full data the
  rebalance is skipped (return None, positions kept). With the S&P 500 this
  should never occur.
* Leg weights are 1/q each, scaled down by one part in 1e9 so floating-point
  rounding never pushes gross exposure above the 2.0 limit.
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BLOCK = 21
N_BLOCKS = 12
N_RETURNS = BLOCK * N_BLOCKS  # 252
MIN_STOCKS = 50
LEG_TOTAL = 1.0
SAFETY = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < N_RETURNS + 1:
            return None
        window = prices.iloc[-(N_RETURNS + 1):]
        window = window.loc[:, window.notna().all(axis=0)]
        rets = window.pct_change().iloc[1:]
        rets = rets.loc[:, np.isfinite(rets.to_numpy()).all(axis=0)]
        if rets.shape[1] < MIN_STOCKS:
            return None

        values = rets.to_numpy().reshape(N_BLOCKS, BLOCK, rets.shape[1])
        monthly_max = values.max(axis=1)              # (12, n); last row = latest block
        _persistent = monthly_max.mean(axis=0)        # P (not used for the sort)
        transitory = monthly_max[-1] - monthly_max[:-1].mean(axis=0)

        t = pd.Series(transitory, index=rets.columns).sort_index()
        t = t.sort_values(kind="mergesort")           # stable: ties by ticker
        q = len(t) // 5
        if q == 0:
            return None

        w = LEG_TOTAL / q * SAFETY
        out: dict[str, float] = {}
        for ticker in t.index[:q]:
            out[str(ticker)] = float(w)
        for ticker in t.index[-q:]:
            out[str(ticker)] = float(-w)
        return out
