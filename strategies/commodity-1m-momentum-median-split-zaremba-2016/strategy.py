"""Commodity 1-month momentum, median long-short.

Paper: Zaremba, A. (2016), "Strategies Based on Momentum and Term Structure in
Financialized Commodity Markets", Business and Economics Research Journal 7(1),
31-46. doi:10.20409/berj.2016116803

Rules (meta.json "rules"):
1. Universe: the 23 commodity futures listed in instruments. At each month-end
   decision date, use only the markets that have a valid price at that date and
   one month earlier.
2. Signal: the 1-month return of each future, equal to the close on the current
   month-end session divided by the close on the previous month-end session,
   minus 1. These are back-adjusted continuous series, so use ratios only.
3. Rank the markets by this return. Take the top half (N//2 markets) as winners
   and the bottom half (N//2 markets) as losers. If N is odd, the middle market
   gets weight 0.
4. Weights: each winner gets +0.5/(N//2) and each loser gets -0.5/(N//2). Long
   exposure is 0.5 and short exposure is 0.5, so gross exposure is 1 and net
   exposure is 0. Remaining capital is cash earning nothing.
5. Hold until the next month-end, then re-sort and rebalance fully. If fewer
   than 6 markets have valid data, hold no positions.

Implementation notes
* The current month-end close is the decision date's close (last row). The
  previous month-end close is the row of the last NYSE session of the prior
  calendar month in the window (that exact session, not the last non-NaN value).
  The engine's forced initial decision is not a month-end; there the latest close
  stands in for the current month-end close.
* A price is valid if it is finite and positive at both dates.
* Ties in the return are broken deterministically by ticker name.
* lookback = 60 sessions always contains the previous month-end session.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIDE_EXPOSURE = 0.5
MIN_MARKETS = 6


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        periods = prices.index.to_period("M")
        prior = prices.loc[periods < periods[-1]]
        if prior.empty:
            return {}
        current = prices.iloc[-1]
        previous = prior.iloc[-1]

        returns: list[tuple[float, str]] = []
        for t in self.universe:
            if t not in prices.columns:
                continue
            p1 = float(current[t])
            p0 = float(previous[t])
            if math.isfinite(p1) and math.isfinite(p0) and p1 > 0.0 and p0 > 0.0:
                returns.append((p1 / p0 - 1.0, t))

        n = len(returns)
        if n < MIN_MARKETS:
            return {}
        k = n // 2
        ranked = sorted(returns, key=lambda x: (-x[0], x[1]))
        w = SIDE_EXPOSURE / k
        out: dict[str, float] = {}
        for _, t in ranked[:k]:
            out[t] = float(w)
        for _, t in ranked[-k:]:
            out[t] = float(-w)
        return out
