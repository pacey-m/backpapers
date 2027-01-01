"""Commodity futures six-month momentum (five winners minus five losers).

Paper: Bakshi, G., Gao, X. and Rossi, A. G. P. (2017), "Understanding the Sources
of Risk Underlying the Cross Section of Commodity Returns", Management Science.
doi:10.1287/mnsc.2017.2840

Rules (meta.json "rules"):
1. The universe is 21 commodity futures (front contract): corn, soybeans, Chicago
   wheat, soybean meal, soybean oil, coffee, sugar, cocoa, cotton, WTI crude oil,
   heating oil, natural gas, RBOB gasoline, live cattle, lean hogs, feeder cattle,
   gold, silver, copper, platinum and palladium.
2. At the last session of each month, measure each future's return over the
   previous six months, including the month just ended with no skipped month: the
   back-adjusted close at this month-end divided by the close at the month-end six
   months earlier, minus 1. This ranks the same way as the geometric average of the
   six monthly excess returns. Only futures with prices at both dates are ranked.
3. Buy the five futures with the highest six-month return, each at a weight of
   +20% of NAV (+100% long in total).
4. Short the five futures with the lowest six-month return, each at a weight of
   -20% of NAV (-100% short in total).
5. Hold these positions for one month, then re-rank and reset to equal weights at
   the next month-end. All other futures have zero weight.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window. The decision date's month supplies the current month-end. (The engine's
  one forced initial decision is not a month-end; there the latest close stands
  in for it.)
* If fewer than 10 futures have a valid signal, nothing is held, so the long and
  short legs never overlap.
* Equal returns are ordered alphabetically by ticker.
* The 20% weight is shaved by a negligible relative amount (1e-12) so that
  floating-point summation cannot push gross exposure above the limit of 2.
* lookback = 160 sessions (about 7.6 months) always contains the month-end six
  months before the current one.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 6
LEG_SIZE = 5
WEIGHT = 0.20 * (1.0 - 1e-12)


class Strategy(BaseStrategy):
    universe = [
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
        "CL=F", "HO=F", "NG=F", "RB=F",
        "LE=F", "HE=F", "GF=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
    ]
    rebalance = "M"
    lookback = 160

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) <= FORMATION_MONTHS:
            return {}

        momentum = month_end.iloc[-1] / month_end.iloc[-1 - FORMATION_MONTHS] - 1.0
        momentum = momentum.replace([np.inf, -np.inf], np.nan).dropna()
        if len(momentum) < 2 * LEG_SIZE:
            return {}

        # Sort by ticker first, then stably by return, so ties are deterministic.
        ranked = momentum.sort_index().sort_values(ascending=False, kind="stable")
        target = {ticker: WEIGHT for ticker in ranked.index[:LEG_SIZE]}
        target.update({ticker: -WEIGHT for ticker in ranked.index[-LEG_SIZE:]})
        return target
