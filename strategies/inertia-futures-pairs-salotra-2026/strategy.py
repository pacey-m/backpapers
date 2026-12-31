"""Monthly relative inertia across futures pairs.

Paper: Salotra, G. and Pinsky, E. (2026), "Inertia or Reversal? Cost-Aware
Optimization of Growth-Value Rotation with Exchange-Traded Funds", Risks 14, 262.
doi:10.3390/risks14110262
(The futures pairs are an extension of the paper's signal; it tests equity ETFs only.)

Rules (meta.json "rules"):
1. Trade six pairs of futures (our choice): GC=F and SI=F, CL=F and BZ=F, ZC=F and
   ZW=F, LE=F and HE=F, ZF=F and ZB=F, 6A=F and 6C=F. Each pair is treated
   independently.
2. At the last session of each month, compute each contract's total return over the
   month just completed: its daily returns compounded, which equals this month-end
   close divided by the previous month-end close, minus 1.
3. In each pair, apply inertia: the contract with the higher monthly return is the
   winner and is held long, and the other contract is held short.
4. If the two monthly returns in a pair are exactly equal, keep that pair's previous
   positions. If there is no previous position, leave the pair flat (our choice).
5. Give each pair one sixth of NAV and take the rule's position relative to a 50/50
   mix: a weight of +1/12 of NAV on the winner and -1/12 on the loser (equal capital
   across pairs is our choice). Gross exposure is 100% of NAV, net notional is zero,
   and there is no volatility or beta scaling, filter or stop.
6. Decide at the month-end close, trade at the next session's close and hold until
   the next month-end decision.

Implementation notes
* A month-end close is the last available close of a calendar month in the window.
  Only ratios of the back-adjusted prices are used.
* The engine's forced first decision is not a month-end. There the current, partial
  month is dropped, so the signal is the return of the last completed month.
* An exact tie returns None for both contracts: the engine keeps the positions held
  (not traded), and a pair with no position stays flat.
* A pair lacking a price at either month-end for either contract is set to 0.
  Its one sixth of NAV is not redistributed to the other pairs.
* Trading at the next session's close is handled by the engine.
* lookback = 70 sessions always contains the two latest completed month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = (
    ("GC=F", "SI=F"),
    ("CL=F", "BZ=F"),
    ("ZC=F", "ZW=F"),
    ("LE=F", "HE=F"),
    ("ZF=F", "ZB=F"),
    ("6A=F", "6C=F"),
)
LEG_WEIGHT = 1.0 / 12.0


class Strategy(BaseStrategy):
    universe = [ticker for pair in PAIRS for ticker in pair]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.loc[month_end.index < ctx.date.to_period("M")]
        if len(month_end) < 2:
            return {ticker: 0.0 for ticker in self.universe}

        returns = month_end.iloc[-1] / month_end.iloc[-2] - 1.0

        target: dict[str, float | None] = {}
        for first, second in PAIRS:
            r_first = float(returns[first])
            r_second = float(returns[second])
            if not (np.isfinite(r_first) and np.isfinite(r_second)):
                target[first], target[second] = 0.0, 0.0
            elif r_first > r_second:
                target[first], target[second] = LEG_WEIGHT, -LEG_WEIGHT
            elif r_second > r_first:
                target[first], target[second] = -LEG_WEIGHT, LEG_WEIGHT
            else:
                target[first], target[second] = None, None
        return target
