"""Return-weighted 6-month relative strength across 32 futures.

Paper: Conrad, J. S. and Kaul, G. (1998), "An Anatomy of Trading Strategies",
Review of Financial Studies 11(3), 489-519. doi:10.1093/rfs/11.3.489

Rules (meta.json "rules"):
1. Universe: the 32 futures listed in instruments (front contract, back-adjusted
   daily settlement prices). Decide on the last session of each month.
2. Month-end price of a market: its last available close in that calendar month.
3. For a formation month-end f, each market's formation return is
   r_i = P_i(f) / P_i(f - 6 month-ends) - 1. A market is eligible for that
   formation date only if it has a positive price at both month-ends (the price
   used must fall within the respective calendar month).
4. Let r_bar be the simple average of r_i over the eligible markets. The raw
   weight of each eligible market is r_i - r_bar: positive (long) for relative
   winners and negative (short) for relative losers. Ineligible markets get zero.
5. Scale that formation date's raw weights by 2 divided by the sum of their
   absolute values, so that the cohort is long 100% and short 100% of NAV in
   notional terms. A cohort with fewer than 10 eligible markets, or with a zero
   sum of absolute raw weights, is not formed.
6. Holding period of six months with overlapping cohorts: the target weight of
   each market is the simple average of its cohort weights formed at the current
   month-end and at each of the five previous month-ends (average over the
   cohorts that could be formed).
7. No skipped month between formation and holding, no volatility scaling and no
   other caps. Gross exposure is at most 200% of NAV and is usually lower because
   positions in different cohorts partly offset. Net notional exposure is zero.
8. If no cohort can be formed, hold no positions.

Implementation notes
* Month-end prices are the last non-missing close of each market in each
  calendar month of the window. The month containing the decision date is the
  current one. (The engine's one forced initial decision is not a month-end;
  there the latest close stands in for the current month-end price.)
* The six cohorts need 12 month-ends (formation months t to t-5, each looking
  back six months). lookback = 270 sessions always contains them.
* All cohorts are rebuilt from the price window on every call, so no state is kept.
* Gross exposure is held a hair under 2 only to absorb floating-point rounding.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 6
COHORTS = 6
MIN_ELIGIBLE = 10
COHORT_GROSS = 2.0
GROSS_CAP = 2.0 - 1e-9  # floating-point guard for the engine's gross limit


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "CL=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F",
    ]
    rebalance = "M"
    lookback = 270

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices[self.universe].groupby(prices.index.to_period("M")).last()
        month_end = month_end.where(month_end > 0)

        total = pd.Series(0.0, index=self.universe)
        formed = 0
        for age in range(COHORTS):
            end = len(month_end) - 1 - age
            start = end - FORMATION_MONTHS
            if start < 0:
                break
            returns = (month_end.iloc[end] / month_end.iloc[start] - 1.0).dropna()
            if len(returns) < MIN_ELIGIBLE:
                continue
            raw = returns - returns.mean()
            gross = float(raw.abs().sum())
            if gross <= 0.0:
                continue
            cohort = raw * (COHORT_GROSS / gross)
            total = total + cohort.reindex(self.universe, fill_value=0.0)
            formed += 1

        if formed == 0:
            return {t: 0.0 for t in self.universe}

        target = total / formed
        target_gross = float(target.abs().sum())
        if target_gross > GROSS_CAP:
            target = target * (GROSS_CAP / target_gross)
        return {t: float(target[t]) for t in self.universe}
