"""Cross-asset futures momentum, 30/30 winners minus losers.

Paper: Artmann, S., Finter, P. and Kempf, A. (2012), "Determinants of Expected
Stock Returns: Large Sample Evidence from the German Market", Journal of
Business Finance & Accounting. doi:10.1111/j.1468-5957.2012.02286.x
(The paper sorts German stocks; here the same sort is applied to futures.)

Rules (meta.json "rules"):
1. Universe: the 35 futures listed in the instruments (front contract,
   back-adjusted). On each decision date a market is eligible if it has a price
   at both month-ends needed for the signal (our choice of universe and
   eligibility).
2. Decide on the last session of each month m. For each eligible market, the
   momentum signal is the cumulative return from the last close of month m-12 to
   the last close of month m-1, that is P(end of m-1) / P(end of m-12) - 1. This
   covers the 11 months t-12 to t-2 relative to the holding month t = m+1 and
   skips the most recent month m.
3. Rank the eligible markets by the signal. With N eligible markets, set
   k = floor(0.3 * N + 0.5) (rounding is our choice). The k highest form the
   winner group, the k lowest form the loser group, and the rest are not held.
4. Weights are equal within each group: +1/k of NAV for each winner and -1/k
   for each loser, giving 100% long and 100% short notional. All other markets
   get weight 0 (scaling each leg to 100% of NAV is our choice for the paper's
   top-minus-bottom return difference).
5. Re-form both groups every month and hold the positions until the next
   month-end decision, with no overlapping portfolios, volatility scaling,
   filters or stops.

Implementation notes
* A month-end price is the last available close of that calendar month in the
  window. The decision date's month is m. (The engine's one forced initial
  decision is not a month-end; there the current, unfinished month stands in for
  m.)
* Thirteen month-ends (m-12 to m) are required; with fewer, or with no eligible
  market, every weight is zero.
* k is computed in integer arithmetic as (3 * N + 5) // 10, which equals
  floor(0.3 * N + 0.5) without floating-point error. If k = 0, nothing is held.
* Ties in the signal are broken by the order of the instruments list.
* Each weight is shrunk by one part in a billion so that floating-point error
  cannot push gross exposure above 2.
* lookback = 300 sessions (about 14 months) always contains the 13 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12  # signal starts at the end of month m-12
SKIP_MONTHS = 1        # and stops at the end of month m-1
GROUP_TENTHS = 3       # each group is 30% of the eligible markets
LEG_NOTIONAL = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F",
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_MONTHS + 1:
            return target

        start = month_end.iloc[-1 - FORMATION_MONTHS]
        end = month_end.iloc[-1 - SKIP_MONTHS]
        signal = end / start - 1.0

        # Kept in instrument-list order, so the stable sort breaks ties by it.
        eligible = [
            t for t in self.universe
            if t in signal.index and math.isfinite(signal[t])
        ]
        k = (GROUP_TENTHS * len(eligible) + 5) // 10
        if k == 0:
            return target

        ranked = sorted(eligible, key=lambda t: -float(signal[t]))
        size = LEG_NOTIONAL / k
        for ticker in ranked[:k]:
            target[ticker] = size
        for ticker in ranked[-k:]:
            target[ticker] = -size
        return target
