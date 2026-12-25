"""Composite factor timing of government bonds.

Paper: Thomann, A. (2019), "Appendix to 'Factor-Based Tactical Bond Allocation
and Interest Rate Risk Management'", SSRN Electronic Journal.
https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3147997

Rules (meta.json "rules"):
1. Trade two sleeves: the short-duration sleeve in ZT=F (2-year T-note future)
   and the long-duration sleeve in ZN=F (10-year T-note future). Each sleeve has
   a maximum notional of 50% of NAV.
2. Decide on the last session of each month. A 12-month return is the latest
   month-end close of the back-adjusted futures price divided by the month-end
   close 12 months earlier, minus 1.
3. Factor 1, bond trend (separately for each bond future): 1 if that future's
   12-month return is above zero, otherwise 0.
4. Factor 2, carry (separately for each bond future): 1 if that future's
   annualised roll yield on the decision date is above zero, otherwise 0 (also 0
   if it is not available).
5. Factor 3, equity market (same for both sleeves): 1 if the 12-month return of
   ES=F is below zero, otherwise 0.
6. Factor 4, commodity market (same for both sleeves): take the simple average
   of the 12-month returns of CL=F, HG=F and GC=F. The factor is 1 if that
   average is below zero, otherwise 0.
7. The composite score of a sleeve is the equal-weighted average of its four
   factors, so it is 0, 0.25, 0.5, 0.75 or 1.
8. The target weight of each bond future is 0.5 times its composite score. The
   rest stays in cash, and there are no short positions.
9. ES=F, CL=F, HG=F and GC=F always have weight 0.
10. If there are fewer than 13 month-end closes for any input, hold no position.
    On average the strategy is expected to be well under fully invested, with
    roughly half or more of the maximum notional in cash.

Implementation notes
* A month-end close is the last available close in each calendar month up to the
  decision date. The engine's one forced initial decision is not a month-end;
  there the latest close stands in for the current month-end close.
* A return is unavailable if either close is missing or the denominator is zero
  or negative. An unavailable return scores 0 for its factor. The commodity
  average uses the available returns only, and factor 4 is 0 if there are none.
* The roll yield is ctx.carry on the decision date.
* lookback = 300 sessions always contains at least 13 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

BONDS = ["ZT=F", "ZN=F"]
EQUITY = "ES=F"
COMMODITIES = ["CL=F", "HG=F", "GC=F"]
RETURN_MONTHS = 12
SLEEVE_MAX = 0.5
N_FACTORS = 4


class Strategy(BaseStrategy):
    universe = ["ZT=F", "ZN=F", "ES=F", "CL=F", "HG=F", "GC=F"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if any(month_end[t].count() < RETURN_MONTHS + 1 for t in self.universe):
            return target

        latest = month_end.iloc[-1]
        earlier = month_end.iloc[-(RETURN_MONTHS + 1)]
        returns: dict[str, float] = {}
        for ticker in self.universe:
            end = float(latest[ticker])
            start = float(earlier[ticker])
            if pd.notna(end) and pd.notna(start) and start > 0.0:
                returns[ticker] = end / start - 1.0

        equity_factor = 1.0 if EQUITY in returns and returns[EQUITY] < 0.0 else 0.0

        available = [returns[t] for t in COMMODITIES if t in returns]
        commodity_factor = 1.0 if available and sum(available) / len(available) < 0.0 else 0.0

        for bond in BONDS:
            trend_factor = 1.0 if bond in returns and returns[bond] > 0.0 else 0.0
            roll_yield = ctx.carry.get(bond)
            carry_factor = 1.0 if roll_yield is not None and roll_yield > 0.0 else 0.0
            score = (trend_factor + carry_factor + equity_factor + commodity_factor) / N_FACTORS
            target[bond] = float(SLEEVE_MAX * score)

        return target
