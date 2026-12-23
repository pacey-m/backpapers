"""12-1 momentum decile long-short on point-in-time S&P 500 members.

Paper: Naidu, H. (2026), "How Much Data Does an Information Coefficient Need?
The Sampling Distribution of a Cross-Sectional IC, and Why Breadth Does Not Buy
Precision", SSRN. doi:10.2139/ssrn.7672859

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date, taken from the adjusted
   closes supplied.
2. At each month-end session, for every stock with a full price history, compute
   the 12-1 momentum signal: close at 21 sessions before the decision date
   divided by close at 252 sessions before it, minus 1. This skips the most
   recent month.
3. Drop stocks with missing prices over the window. Rank the rest by the signal.
4. Long the top 10% by signal, equal weighted, with total long weight +1.0.
5. Short the bottom 10% by signal, equal weighted, with total short weight -1.0.
   Gross exposure is 2 and net exposure is 0.
6. Hold until the next month-end, then recompute and rebalance fully. No stops
   or other filters.

Implementation notes
* Positional offsets on the window: the decision-date close is row -1, so the
  signal is P[-22] / P[-253] - 1. lookback = 253 rows exactly covers it.
* "Full price history" / "missing prices over the window" is read as: the stock
  has a non-NaN close on every one of the 253 rows. Stocks with a non-positive
  or non-finite signal input are also skipped.
* Leg size n = max(1, round(0.1 * N)) with N the number of eligible stocks
  (capped at N // 2 so the legs never overlap). Ties are broken by ticker.
* Each leg's per-stock weight is (1 - 1e-12) / n so floating-point rounding can
  never push gross exposure above the 2.0 limit; this is numerical only.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close as the decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21            # sessions skipped (most recent month)
FORMATION = 252      # sessions back for the start of the formation period
DECILE = 0.10
LEG_GROSS = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = FORMATION + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):]
        complete = window.columns[window.notna().all(axis=0).to_numpy()]
        if len(complete) == 0:
            return {}
        recent = window[complete].iloc[-(SKIP + 1)].astype(float)
        start = window[complete].iloc[0].astype(float)
        valid = (start > 0) & (recent > 0)
        signal = (recent[valid] / start[valid] - 1.0)
        signal = signal[np.isfinite(signal.to_numpy())]

        n_stocks = len(signal)
        if n_stocks < 2:
            return {}
        n = min(max(1, int(round(DECILE * n_stocks))), n_stocks // 2)

        table = pd.DataFrame({"sig": signal.to_numpy(), "tic": [str(t) for t in signal.index]})
        longs = table.sort_values(["sig", "tic"], ascending=[False, True]).iloc[:n]["tic"]
        shorts = table.sort_values(["sig", "tic"], ascending=[True, True]).iloc[:n]["tic"]

        w = LEG_GROSS / n
        out: dict[str, float] = {}
        for t in longs:
            out[t] = float(w)
        for t in shorts:
            out[t] = float(-w)
        return out
