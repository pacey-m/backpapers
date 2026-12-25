"""Relative mean reversion across commodity futures.

Paper: Balvers, R. J., Wu, Y. and Gilliland, E. (2000), "Mean Reversion across
National Stock Markets and Parametric Contrarian Investment Strategies", The
Journal of Finance 55(2), 745-772. doi:10.1111/0022-1082.00225
(Applying the rule to commodity futures is an extension of the paper.)

Rules (meta.json "rules"):
1. Universe: the 14 commodity futures CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F,
   ZW=F, LE=F, HE=F, KT=F, YO=F, CJ=F and TT=F, using the back-adjusted
   front-contract price series.
2. Decide on the last session of each month. Take the month-end closes (the last
   available close of each calendar month, the current decision date included)
   for the latest 33 months.
3. A market is eligible if it has a positive price at all 33 month-ends
   (forward-fill missing daily closes before taking month-ends).
4. For each eligible market i and month-end t, compute
   x(i,t) = ln(P(i,t) / P(i,first)), where P(i,first) is the price at the oldest
   of the 33 month-ends.
5. Compute the relative price y(i,t) = x(i,t) minus the equal-weighted average of
   x(j,t) over all eligible markets j at the same month-end.
6. The signal is the deviation from the usual level: d(i) = y(i, current
   month-end) minus the simple average of y(i,t) over all 33 month-ends (current
   one included).
7. Rank eligible markets by d. Go long the 4 with the lowest d, each with weight
   +25% of NAV in notional. Go short the 4 with the highest d, each with weight
   -25%. Break ties by ticker in alphabetical order.
8. All other markets get zero weight. Total exposure is 100% long and 100% short.
9. If fewer than 8 markets are eligible, hold no positions.
10. Hold the positions until the next month-end, then rebalance to the new target
    weights.

Implementation notes
* The decision date's close is the latest "month-end". The engine's one forced
  initial decision is not a calendar month-end; the latest close stands in.
* lookback = 700 sessions always contains 33 month-ends. If fewer than 33 are
  available, all weights are zero.
* The roll yield (ctx.carry) is not used.
* If values tie so that a market could fall in both legs, it stays long and the
  short leg is filled from the remaining markets.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS = 33
PER_SIDE = 4
SLICE = 0.25
MIN_ELIGIBLE = 8


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F",
        "ZW=F", "LE=F", "HE=F", "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        filled = prices.ffill()
        month_end = filled.groupby(filled.index.to_period("M")).last()
        if len(month_end) < MONTHS:
            return target
        window = month_end.iloc[-MONTHS:]

        eligible = [t for t in self.universe if t in window.columns and bool((window[t] > 0.0).all())]
        if len(eligible) < MIN_ELIGIBLE:
            return target

        panel = window[eligible]
        x = np.log(panel / panel.iloc[0])
        y = x.sub(x.mean(axis=1), axis=0)
        d = y.iloc[-1] - y.mean(axis=0)

        longs = sorted(eligible, key=lambda t: (float(d[t]), t))[:PER_SIDE]
        remaining = [t for t in eligible if t not in longs]
        shorts = sorted(remaining, key=lambda t: (-float(d[t]), t))[:PER_SIDE]

        for t in longs:
            target[t] = SLICE
        for t in shorts:
            target[t] = -SLICE
        return target
