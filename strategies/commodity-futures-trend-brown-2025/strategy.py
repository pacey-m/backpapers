"""Commodity futures 12-month trend, long/short.

Paper: Brown, R. (2025), "Optimal Use of Commodities across Different
Portfolios", The Journal of Beta Investment Strategies.
doi:10.3905/jbis.2025.1.090

Rules (meta.json "rules"):
1. Rebalance on the last session of each month.
2. For each of the 19 futures, take the month-end back-adjusted close of the
   current month (the decision date) and the month-end close 12 months earlier.
   Month-end closes are the last available close in each calendar month.
3. Compute the 12-month return as the current month-end close divided by the
   month-end close 12 months earlier, minus 1. No month is skipped.
4. A market is eligible if both closes exist and are positive. Let N be the
   number of eligible markets on that date.
5. For each eligible market, set the weight to +1/N if its 12-month return is
   above zero, -1/N if it is below zero, and 0 if it is exactly zero.
   Ineligible markets get weight 0.
6. Weights are notional exposure as a fraction of NAV, so gross exposure is at
   most 100%. There is no volatility scaling, sector balancing or leverage.
   Hold the weights until the next month-end.

Implementation notes
* Month-end closes are the last valid close of each calendar month in the
  window. A market with no close in a whole month is not forward-filled: it is
  ineligible if that month is one of the two compared.
* The two months compared are the decision date's calendar month and the
  calendar month 12 before it.
* The engine's one forced initial decision is not a month-end; there the latest
  available close of that month stands in for the month-end close.
* A market with a zero return is eligible, so it counts in N.
* lookback = 300 sessions always reaches the month-end 12 months earlier.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        current_month = ctx.date.to_period("M")
        pair = month_end.reindex([current_month - MOMENTUM_MONTHS, current_month])
        past = pair.iloc[0]
        current = pair.iloc[1]

        # Comparisons with NaN are False, so a missing close makes a market ineligible.
        eligible = [t for t in self.universe if past[t] > 0.0 and current[t] > 0.0]

        target = {t: 0.0 for t in self.universe}
        if not eligible:
            return target

        size = 1.0 / len(eligible)
        for ticker in eligible:
            momentum = float(current[ticker] / past[ticker]) - 1.0
            if momentum > 0.0:
                target[ticker] = size
            elif momentum < 0.0:
                target[ticker] = -size
        return target
