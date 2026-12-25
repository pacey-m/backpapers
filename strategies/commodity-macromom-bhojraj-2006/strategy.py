"""Commodity futures momentum (macromomentum rule, 6-month overlapping).

Paper: Bhojraj, S. and Swaminathan, B. (2006), "Macromomentum: Returns
Predictability in International Equity Indices", The Journal of Business 79(1),
429-451. doi:10.1086/497416
(The paper studies equity indices; applying the ranking rule to commodity
futures is an extension.)

Rules (meta.json "rules"):
1. Universe: the 20 commodity futures CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F,
   HG=F, PL=F, ZC=F, ZS=F, ZW=F, ZM=F, ZL=F, LE=F, HE=F, KT=F, YO=F, CJ=F and
   TT=F.
2. On the last session of each month, take each market's month-end price: its
   last available close in that calendar month of the back-adjusted
   front-contract series.
3. Formation signal for a month-end t: the month-end price at t divided by the
   month-end price six months earlier, minus 1. No month is skipped. A market is
   eligible for that formation date only if it has both prices.
4. Rank the eligible markets by the signal. Let n be the number of eligible
   markets divided by 4, rounded down (5 when all 20 are eligible). The n
   highest form the winners and the n lowest form the losers.
5. A cohort holds each winner at +1/n of NAV and each loser at -1/n of NAV (100%
   long and 100% short notional). If fewer than 8 markets are eligible, that
   cohort is empty (all zero weights).
6. Overlapping 6-month holding: the target weight of each market is the sum of
   its weights in the six cohorts formed at the current month-end and the five
   preceding month-ends, divided by 6. Empty cohorts still count in the divisor.
7. Rebalance monthly to these target weights. Markets in no cohort, or whose
   long and short positions cancel, get zero weight. Gross exposure is therefore
   at most 200% of NAV. No volatility scaling is applied.

Implementation notes
* Month-end prices are the last non-missing close of each market within each
  calendar month; nothing is carried forward from earlier months.
* The six cohorts are recomputed from history on every call, so no state is kept.
  They need 12 month-ends (t-11 to t); lookback = 270 sessions covers them.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end price.
* Ties in the ranking are broken by ticker name in alphabetical order.
* Weights are rounded to 12 decimals to remove floating-point residue, so that
  cancelling long and short positions give exactly zero.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 6
HOLDING_MONTHS = 6
GROUPS = 4
MIN_ELIGIBLE = 8


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 270

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        signals = month_end / month_end.shift(FORMATION_MONTHS) - 1.0

        total = {ticker: 0.0 for ticker in self.universe}
        for _, signal in signals.iloc[-HOLDING_MONTHS:].iterrows():
            eligible = [t for t in self.universe if math.isfinite(signal[t])]
            if len(eligible) < MIN_ELIGIBLE:
                continue
            n = len(eligible) // GROUPS
            ranked = sorted(eligible, key=lambda t: (-float(signal[t]), t))
            for ticker in ranked[:n]:
                total[ticker] += 1.0 / n
            for ticker in ranked[-n:]:
                total[ticker] -= 1.0 / n

        return {t: round(total[t] / HOLDING_MONTHS, 12) for t in self.universe}
