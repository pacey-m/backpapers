"""Synthetic infrastructure: covered calls plus inflation-linked bonds.

Paper: Bird, R., Liem, H. and Thorp, S. (2012), "Infrastructure: Real Assets and
Real Returns", European Financial Management. doi:10.1111/j.1468-036x.2012.00650.x

Rules (meta.json "rules"):
1. Decide on the last session of each month. Use three series: XLU (the listed
   infrastructure and utility returns to be replicated, never held), PBP (the
   S&P 500 covered-call factor) and TIP (the inflation-linked bond factor).
2. For each series take the adjusted close on the last session of every month,
   including the decision month, and compute monthly log total returns.
3. The initial estimation window is the first three calendar years of data,
   January 2015 to December 2017 (35 monthly returns). The first weights are set
   at the end of December 2017 and held in January 2018. Each later decision uses
   all monthly returns from the start of the data up to and including the decision
   month (an expanding window that grows by one month at each decision). With
   fewer than 35 monthly returns, hold cash.
4. Regress XLU's monthly returns on PBP's and TIP's with an intercept, the two
   slopes being dollar weights that sum to 1 and are each between 0 and 1 (our
   choice of regression form). With d = PBP return minus TIP return and z = XLU
   return minus TIP return, the PBP weight is cov(z, d) / var(d), clipped to the
   range 0 to 1, and the TIP weight is 1 minus the PBP weight.
5. Hold PBP and TIP at these weights (long only, fully invested, XLU at zero) for
   the following month, then re-estimate and reset the weights at the next
   month-end.

Implementation notes
* expanding = True: ``prices`` holds every session since the data begin, so the
  estimation window grows by one month at each decision.
* A month-end close is the last available close of each calendar month. Only
  returns for which all three series have a value are used.
* The engine's one forced initial decision, two sessions before 2018-01-01, is
  not a month-end; there the latest close stands in for December 2017's.
* cov and var both use ddof = 1.
* If there are fewer than 35 returns or var(d) is zero, all weights are zero.
* The target weights are returned at every month-end, so the holdings are reset
  even when the estimate has barely changed.
* lookback = 740 sessions is what the first decision needs (36 month-ends from
  January 2015 to December 2017).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET = "XLU"
CALL_FACTOR = "PBP"
BOND_FACTOR = "TIP"
MIN_RETURNS = 35


class Strategy(BaseStrategy):
    universe = ["PBP", "TIP", "XLU"]
    rebalance = "M"
    lookback = 740
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {CALL_FACTOR: 0.0, BOND_FACTOR: 0.0, TARGET: 0.0}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        returns = np.log(month_end).diff().dropna()
        if len(returns) < MIN_RETURNS:
            return cash

        bond = returns[BOND_FACTOR].to_numpy()
        d = returns[CALL_FACTOR].to_numpy() - bond
        z = returns[TARGET].to_numpy() - bond

        cov = np.cov(z, d, ddof=1)
        var_d = float(cov[1, 1])
        if not var_d > 0.0:
            return cash

        weight = min(max(float(cov[0, 1]) / var_d, 0.0), 1.0)
        return {CALL_FACTOR: weight, BOND_FACTOR: 1.0 - weight, TARGET: 0.0}
