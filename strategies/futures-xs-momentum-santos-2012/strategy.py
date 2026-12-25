"""Cross-sectional momentum across commodity, bond, equity-index and currency futures.

Paper: Santos, J. O. dos, Fama, R. and Mussa, A. (2012), "A adição do fator de
risco momento ao modelo de precificação de ativos dos três fatores de Fama e
French aplicado ao mercado acionário brasileiro", Revista de Gestão.
doi:10.5700/rege473

Rules (meta.json "rules"):
1. Universe: the 35 futures listed in instruments, using back-adjusted daily
   settlement prices of the front contract.
2. Decide on the last session of each month. For each market, take the month-end
   price as the last available close in each calendar month. The current month
   (ending on the decision date) is month t.
3. Momentum signal: price at the end of month t-1 divided by price at the end of
   month t-12, minus 1. This is an 11-month return covering the past 12 months
   without the latest one.
4. A market is eligible only if it has a price at both month-ends and a price in
   month t. If fewer than 6 markets are eligible, hold no positions.
5. Rank the eligible markets by the signal, from highest to lowest, breaking
   ties by ticker in alphabetical order. Let n be the number of eligible markets
   divided by 3, rounded down (11 when all 35 are eligible).
6. Go long the top n markets, each with weight +0.5/n of NAV, and short the
   bottom n markets, each with weight -0.5/n. All other markets have weight 0.
7. Total long notional is 50% of NAV and total short notional is 50%, so gross
   exposure is 100%. There is no volatility scaling.
8. Hold the positions until the next month-end, when the ranking and weights are
   recomputed.

Implementation notes
* Month-end prices are the last non-missing close within each calendar month,
  with no forward fill across months.
* A market whose back-adjusted price at the end of month t-1 or t-12 is zero or
  negative is treated as ineligible, because the return ratio has no meaning.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the month t price.
* lookback = 300 sessions (about 14 months) covers the 13 month-ends needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12   # the signal starts at the end of month t-12
SKIP_MONTHS = 1         # and ends at the end of month t-1
MIN_ELIGIBLE = 6
GROUPS = 3
LEG_NOTIONAL = 0.5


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
        target = {ticker: 0.0 for ticker in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_MONTHS + 1:
            return target

        current = month_end.iloc[-1]
        end = month_end.iloc[-1 - SKIP_MONTHS]
        start = month_end.iloc[-1 - FORMATION_MONTHS]

        # NaN fails the "> 0" comparisons, so missing month-ends are excluded too.
        eligible = (end > 0.0) & (start > 0.0) & current.notna()
        signal = end[eligible] / start[eligible] - 1.0
        if len(signal) < MIN_ELIGIBLE:
            return target

        ranked = sorted(signal.index, key=lambda ticker: (-float(signal[ticker]), ticker))
        n = len(ranked) // GROUPS
        for ticker in ranked[:n]:
            target[ticker] = LEG_NOTIONAL / n
        for ticker in ranked[-n:]:
            target[ticker] = -LEG_NOTIONAL / n
        return target
