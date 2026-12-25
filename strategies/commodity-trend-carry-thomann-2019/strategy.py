"""Commodity futures timing with agreeing trend and carry signals.

Paper: Thomann, A. (2019), "Appendix to 'Factor-Based Tactical Bond Allocation
and Interest Rate Risk Management'", SSRN Electronic Journal. SSRN 3147997.
(Applying the idea to commodity futures is an extension, not a result of the
paper; see meta.json "replication".)

Rules (meta.json "rules"):
1. The universe is eight commodity futures, front contract: CL=F, HG=F, GC=F,
   NG=F, ZC=F, ZS=F, ZW=F and LE=F.
2. Decide on the last session of each month.
3. Trend score, per market: take the back-adjusted close at the current
   month-end and at the month-end 12 months earlier. The 12-month return is the
   current close divided by the earlier close, minus 1. The score is +1 if it is
   above zero, -1 if below zero and 0 if exactly zero.
4. Carry score, per market: take the annualised roll yield (front contract
   against next contract; positive means backwardation) available on the
   decision date. The score is +1 if it is above zero, -1 if below zero and 0 if
   exactly zero.
5. Position: if both scores are +1, set the weight to +1/8 (12.5% of NAV in
   notional, long). If both are -1, set it to -1/8 (short). In every other case,
   including a missing price history or missing roll yield, set it to 0.
6. The weight of a flat market is not moved to other markets, so gross exposure
   lies between 0% and 100% of NAV. There is no volatility scaling.
7. Hold the positions until the next month-end decision.

Implementation notes
* A month-end close is the last available close of a calendar month in the
  window. The "month-end 12 months earlier" is found by calendar month, so a
  market with no close in that month gets weight 0.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end close.
* An earlier close that is zero or negative has no meaningful return and is
  treated as missing.
* The roll yield is ctx.carry for the front symbol, with no smoothing.
* lookback = 300 sessions always reaches the month-end 12 months earlier.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TREND_MONTHS = 12
SLICE = 1.0 / 8.0


def _score(value: float) -> int:
    """+1 above zero, -1 below zero, 0 if exactly zero."""
    if value > 0.0:
        return 1
    if value < 0.0:
        return -1
    return 0


class Strategy(BaseStrategy):
    universe = ["CL=F", "HG=F", "GC=F", "NG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        current_month = prices.index[-1].to_period("M")
        earlier_month = current_month - TREND_MONTHS

        target = {ticker: 0.0 for ticker in self.universe}
        if earlier_month not in month_end.index:
            return target

        for ticker in self.universe:
            current = month_end.at[current_month, ticker]
            earlier = month_end.at[earlier_month, ticker]
            roll_yield = ctx.carry.get(ticker)
            if roll_yield is None or pd.isna(roll_yield):
                continue
            if pd.isna(current) or pd.isna(earlier) or earlier <= 0.0:
                continue

            trend = _score(float(current / earlier - 1.0))
            carry = _score(float(roll_yield))
            if trend == carry:
                target[ticker] = SLICE * trend

        return target
