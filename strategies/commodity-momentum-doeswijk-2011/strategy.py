"""Commodity futures momentum (blend of 1-month and 12-1 month rankings).

Paper: Doeswijk, R. Q. and van Vliet, P. (2011), "Global Tactical Sector
Allocation: A Quantitative Approach", The Journal of Portfolio Management 38(1).
doi:10.3905/jpm.2011.38.1.029
The paper studies equity sectors. Applying it to commodity futures is an
extension (see meta.json "replication").

Rules (meta.json "rules"):
1. Universe: the 23 commodity futures listed in the instruments, using
   back-adjusted front-contract closes. Decide on the last session of each month.
2. Month-end price: for each market, the last available close within each
   calendar month. Month t is the month ending on the decision date.
3. 1-month signal: the month-end price of month t divided by that of month t-1,
   minus 1.
4. 12-1 signal: the month-end price of month t-1 divided by that of month t-12,
   minus 1. This is an 11-month return that skips the latest month.
5. A market is eligible only if it has a positive month-end price in each of the
   last 13 months (t-12 to t). Both signals use the same eligible set of N
   markets. If N is below 6, hold nothing.
6. Let k be N divided by 3, rounded down (7 when all 23 markets are eligible).
7. 1-month portfolio: rank the eligible markets by the 1-month signal. Give each
   of the top k a weight of +1/k and each of the bottom k a weight of -1/k. All
   others get 0.
8. 12-1 portfolio: do the same using the 12-1 signal.
9. Each market's target weight is 0.5 times its weight in the 1-month portfolio
   plus 0.5 times its weight in the 12-1 portfolio. Opposite positions net off,
   so gross notional exposure is at most 200% of NAV.
10. Hold the weights until the next month-end. There is no volatility scaling.

Implementation notes
* Month-end prices are the last non-NaN close of each calendar month in the
  window. Nothing is forward-filled across months.
* The engine's one forced initial decision is not a month-end. There the latest
  close stands in for the month-end price of month t.
* Ranking ties are broken by the order of the instruments list (stable sort), so
  the top k and bottom k never overlap.
* lookback = 300 sessions always covers the 13 calendar months needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS_NEEDED = 13
MIN_ELIGIBLE = 6
FRACTION_DIVISOR = 3
BLEND = 0.5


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
        target = {t: 0.0 for t in self.universe}

        closes = prices[self.universe]
        month_end = closes.groupby(closes.index.to_period("M")).last()
        if len(month_end) < MONTHS_NEEDED:
            return target
        month_end = month_end.iloc[-MONTHS_NEEDED:]

        positive = (month_end > 0).all(axis=0)
        eligible = [t for t in self.universe if positive[t]]
        if len(eligible) < MIN_ELIGIBLE:
            return target
        k = len(eligible) // FRACTION_DIVISOR

        month_end = month_end[eligible]
        current = month_end.iloc[-1]       # month t
        previous = month_end.iloc[-2]      # month t-1
        year_ago = month_end.iloc[0]       # month t-12

        signals = (current / previous - 1.0, previous / year_ago - 1.0)
        for signal in signals:
            # Best first; the stable sort keeps the instruments order on ties.
            ranked = (-signal).sort_values(kind="stable").index
            for ticker in ranked[:k]:
                target[ticker] += BLEND / k
            for ticker in ranked[-k:]:
                target[ticker] -= BLEND / k

        return target
