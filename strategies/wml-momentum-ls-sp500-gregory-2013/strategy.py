"""Carhart-style winners-minus-losers momentum factor (S&P 500 proxy).

Paper: Gregory, A., Tharyan, R. and Christidis, A. (2013), "Constructing and
Testing Alternative Versions of the Fama-French and Carhart Models in the UK",
Journal of Business Finance & Accounting. doi:10.1111/jbfa.12006

Rules (meta.json "rules"):
1. On the last session of each month, take the current S&P 500 members that
   have at least 253 sessions of adjusted closing prices.
2. For each stock compute the return from the close 252 sessions ago to the
   close 21 sessions ago (the 12-1 month momentum, skipping the latest month).
3. Rank the stocks by this return. The top 30% are winners and the bottom 30%
   are losers.
4. Give each winner a weight of +0.5/N_w and each loser a weight of -0.5/N_l
   (equal weights), where N_w and N_l are the numbers of winners and losers.
   Gross exposure is 1.0 and net exposure is 0.
5. All other stocks get weight 0. Rebalance fully at each month-end, and trades
   execute at the next session's close.

Implementation notes
* The window is the last 253 rows of ``prices`` (the decision date's close and
  the 252 sessions before it). A stock qualifies only if it has a price on every
  one of those 253 sessions; stocks with any missing price are skipped.
* "252 sessions ago" is row -253 and "21 sessions ago" is row -22.
* Bucket size is floor(30% of the qualifying stocks), the same for winners and
  losers. Ties in momentum are broken deterministically by ticker name.
* If fewer than 30 stocks qualify (or the window is shorter than 253 rows),
  the strategy returns None and keeps its previous positions.
* Weights are recomputed from scratch each month; stocks not named get 0.
  The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 253          # sessions of prices required (t and the 252 before it)
SKIP = 21             # skip the latest month
BUCKET = 0.30         # top / bottom 30%
SIDE_WEIGHT = 0.5     # +0.5 long, -0.5 short
MIN_STOCKS = 30


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW:
            return None
        window = prices.iloc[-WINDOW:]
        valid = window.columns[window.notna().all()]
        start = window.iloc[0][valid].astype(float)
        end = window.iloc[-(SKIP + 1)][valid].astype(float)
        mom = end / start - 1.0
        mom = mom[np.isfinite(mom.to_numpy())]
        n = len(mom)
        if n < MIN_STOCKS:
            return None

        ranked = pd.DataFrame({"mom": mom.to_numpy(), "ticker": [str(t) for t in mom.index]})
        ranked = ranked.sort_values(["mom", "ticker"], kind="mergesort")
        k = int(math.floor(BUCKET * n))
        if k == 0:
            return None
        losers = list(ranked["ticker"].iloc[:k])
        winners = list(ranked["ticker"].iloc[-k:])

        out: dict[str, float] = {}
        for t in winners:
            out[t] = SIDE_WEIGHT / len(winners)
        for t in losers:
            out[t] = -SIDE_WEIGHT / len(losers)
        return out
