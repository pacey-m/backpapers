"""Commodity long-term value reversal (losers minus winners).

Paper: Boal, F. and Wiederhold, J. (2021), "Rethinking Commodities",
The Journal of Alternative Investments. doi:10.3905/jai.2021.1.132

Rules (meta.json "rules"):
1. The universe is 23 commodity futures, front contract, back-adjusted: CL, BZ,
   NG, RB, HO, GC, SI, HG, PL, PA, ZC, ZS, ZW, KE, ZM, ZL, LE, HE, GF, KT, YO,
   CJ and TT.
2. Decide on the last session of each month.
3. For each market, take the current month-end close and the month-end close
   30 calendar months earlier (the last available close of that month).
4. The signal is the 30-month price change: current month-end close divided by
   the month-end close 30 months earlier, minus 1. No recent month is skipped.
5. A market is eligible only if both closes exist and are positive.
6. Rank the eligible markets by the signal from lowest to highest. Let N be the
   number of eligible markets and k = floor(N / 3). Ties are broken by ticker in
   alphabetical order.
7. Go long the k markets with the lowest signal (biggest losers), each with
   weight +0.5 / k of NAV.
8. Go short the k markets with the highest signal (biggest winners), each with
   weight -0.5 / k of NAV.
9. All other markets have zero weight. Long notional is 50% of NAV and short
   notional is 50% (gross 100%).
10. If fewer than 6 markets are eligible, hold no positions.
11. Weights are reset to these targets at every month-end.

Implementation notes
* A month-end close is the last non-missing close of the calendar month in the
  window. The reference month is selected by calendar period (decision month
  minus 30), not by row offset. A market with no price in either month is not
  eligible. If the window does not reach the reference month, nothing is held.
* The engine's one forced initial decision is not a month-end; there the latest
  close of the current month stands in for the month-end close.
* Ties: markets are sorted once by (signal, ticker); the first k are bought and
  the last k are sold.
* lookback = 660 sessions covers the 30 months back to the reference month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_MONTHS = 30
MIN_ELIGIBLE = 6
SIDE_NOTIONAL = 0.5


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        current_month = ctx.date.to_period("M")
        reference_month = current_month - SIGNAL_MONTHS
        if reference_month not in month_end.index:
            return {}

        now = month_end.loc[current_month]
        then = month_end.loc[reference_month]
        signal = {
            t: float(now[t] / then[t] - 1.0)
            for t in self.universe
            if now[t] > 0.0 and then[t] > 0.0
        }
        if len(signal) < MIN_ELIGIBLE:
            return {}

        ranked = sorted(signal, key=lambda t: (signal[t], t))
        k = len(ranked) // 3
        target = {t: 0.0 for t in self.universe}
        for t in ranked[:k]:
            target[t] = SIDE_NOTIONAL / k
        for t in ranked[-k:]:
            target[t] = -SIDE_NOTIONAL / k
        return target
