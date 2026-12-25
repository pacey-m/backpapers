"""Commodity futures cross-sectional momentum.

Paper: Asness, C. S., Liew, J. M. and Stevens, R. L. (1997), "Parallels Between
the Cross-Sectional Predictability of Stock and Country Returns", The Journal of
Portfolio Management 23(3), 79-87. doi:10.3905/jpm.1997.409606

Rules (meta.json "rules"):
1. Universe: the 23 commodity futures listed in instruments, using the engine's
   back-adjusted front-contract prices.
2. Decide on the last session of each month. For each market, take the last
   available close of each calendar month, with the decision date giving the
   current month-end t.
3. Signal: the return from the month-end 12 months before t to the month-end 1
   month before t, computed as P(t-1) / P(t-12) - 1. This covers 11 months and
   skips the latest month.
4. A market is eligible only if it has positive prices at both t-12 and t-1 and
   a price within the last 5 sessions up to the decision date.
5. If fewer than 12 markets are eligible, hold no positions.
6. Rank the eligible markets by the signal and set k = floor(number of eligible
   markets / 3), which is 7 when all 23 are eligible.
7. Go long the k markets with the highest signal, each with a weight of +1/k of
   NAV. Go short the k markets with the lowest signal, each with a weight of
   -1/k of NAV. Ties are broken by ticker in alphabetical order.
8. All other markets have zero weight. Long and short notional are each 100% of
   NAV (gross exposure 200%, net zero). Positions are reset to these weights at
   every monthly rebalance.

Implementation notes
* Month-end prices are the last non-NaN close of each calendar month in the
  window. A month with no price for a market stays NaN (no forward fill), so
  that market is ineligible if the month is t-12 or t-1.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for month t.
* Ties: there is one ranking, by signal from high to low and then by ticker
  A to Z. Longs are its first k names and shorts its last k, so the two legs
  never overlap.
* Each weight is shrunk by a factor of 1 - 1e-9 so that floating-point error
  cannot push gross exposure above 2.
* lookback = 300 sessions (about 14 months) covers the 13 month-ends needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
RECENT_SESSIONS = 5
MIN_ELIGIBLE = 12
GROSS_GUARD = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_MONTHS + 1:
            return target

        start = month_end.iloc[-(FORMATION_MONTHS + 1)]
        end = month_end.iloc[-(SKIP_MONTHS + 1)]
        recent = prices.iloc[-RECENT_SESSIONS:].notna().any()

        signal = {
            ticker: float(end[ticker] / start[ticker] - 1.0)
            for ticker in self.universe
            if start[ticker] > 0.0 and end[ticker] > 0.0 and recent[ticker]
        }
        if len(signal) < MIN_ELIGIBLE:
            return target

        ranked = sorted(signal, key=lambda ticker: (-signal[ticker], ticker))
        k = len(ranked) // 3
        size = GROSS_GUARD / k

        for ticker in ranked[:k]:
            target[ticker] = size
        for ticker in ranked[-k:]:
            target[ticker] = -size
        return target
