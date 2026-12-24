"""Weekly liquidity-provision reversal proxy (S&P 500 long-short).

Paper: Kim, M. and Park, J.-W. (2015), "Individual Investor Sentiment and Stock
Returns: Evidence from the Korean Stock Market", Emerging Markets Finance and
Trade. doi:10.1080/1540496x.2015.1062305

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes.
2. Decision on the last session of each week. For each stock with a full
   history, compute the return over the last 5 sessions (close at the decision
   date divided by close 5 sessions earlier, minus 1).
3. Rank stocks by this return. Go long the bottom 10% (weekly losers) with equal
   weights summing to +1.0.
4. Go short the top 10% (weekly winners) with equal weights summing to -1.0.
5. Gross exposure is 2.0 and net exposure is about 0. Hold until the next weekly
   rebalance, then recompute everything. No cash is held beyond rounding.

Implementation notes
* "Full history" means the stock has a finite, positive close on every one of
  the 6 sessions of the window (the decision date and the 5 before it); stocks
  with any missing price in that window are skipped.
* The leg size is floor(10% of the eligible stocks). If that is fewer than 10
  names per leg (or there are fewer than 6 rows of prices), no position is held.
* Ties in the 5-session return are broken by ticker (ascending sort on
  return, then ticker): losers are the first names in that order, winners the
  last.
* Every week the whole book is recomputed and re-sent; stocks not in either leg
  get weight 0 (omitted).
* The engine's forced first decision is not a week-end; the same rule is
  applied there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 5
DECILE = 0.10
MIN_PER_LEG = 10
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):]
        valid = window.notna().all() & np.isfinite(window).all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] == 0:
            return {}

        ret = window.iloc[-1] / window.iloc[0] - 1.0
        ret = ret[np.isfinite(ret)]
        n_leg = int(len(ret) * DECILE)
        if n_leg < MIN_PER_LEG:
            return {}

        ranked = pd.DataFrame({"ret": ret.to_numpy(), "ticker": ret.index.astype(str)})
        ranked = ranked.sort_values(["ret", "ticker"], kind="mergesort")
        losers = list(ranked["ticker"].iloc[:n_leg])
        winners = list(ranked["ticker"].iloc[-n_leg:])

        w = LEG_GROSS / n_leg
        out: dict[str, float] = {t: float(w) for t in losers}
        for t in winners:
            out[t] = float(-w)
        return out
