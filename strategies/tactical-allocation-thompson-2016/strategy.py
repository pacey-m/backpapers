"""Tactical asset allocation with a 12-month trend filter.

Paper: Thompson, B. H. (2016), "Why Tactical Asset Allocation?", The Journal of
Index Investing 7(3). doi:10.3905/jii.2016.7.3.096

Rules (meta.json "rules"):
1. The portfolio has seven equal slices of 1/7 of NAV, one each for SPY, EFA,
   EEM, VNQ, DBC, GLD and TLT.
2. Decide at the last session of each month. Take the month-end adjusted close
   of each ETF (the close on the last session of each calendar month, including
   the decision date).
3. For each of the seven ETFs and for SHY, compute the 12-month total return:
   the current month-end close divided by the month-end close 12 months earlier,
   minus 1.
4. If an ETF's 12-month return is strictly greater than SHY's 12-month return,
   give it a weight of 1/7.
5. Otherwise move its 1/7 slice into SHY. The SHY weight is 1/7 times the number
   of ETFs that fail the test.
6. Weights are long-only and sum to 1; there is no leverage and no short selling.
   Each asset is expected to be switched out for roughly a third of the time.
7. If fewer than 13 month-end closes are available for any of the eight ETFs,
   hold no position.

Implementation notes
* Month-end closes are the last close of each calendar month in the window, so
  the decision date's close is the current month-end close. The engine's one
  forced initial decision is not a month-end; there the latest close stands in
  for it.
* A tie with SHY counts as failing.
* The "roughly a third of the time" in rule 6 is read as a description of the
  expected behaviour, not as a constraint.
* lookback = 300 sessions always reaches back to the month-end 12 months earlier.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RISK_ASSETS = ["SPY", "EFA", "EEM", "VNQ", "DBC", "GLD", "TLT"]
DEFENSIVE = "SHY"
RETURN_MONTHS = 12
SLICE = 1.0 / 7.0


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "VNQ", "DBC", "GLD", "TLT", "SHY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices[self.universe].groupby(prices.index.to_period("M")).last()
        recent = month_end.iloc[-(RETURN_MONTHS + 1):]
        if len(recent) < RETURN_MONTHS + 1 or bool(recent.isna().any().any()):
            return {}

        returns = recent.iloc[-1] / recent.iloc[0] - 1.0
        hurdle = float(returns[DEFENSIVE])

        target: dict[str, float] = {}
        failed = 0
        for ticker in RISK_ASSETS:
            if float(returns[ticker]) > hurdle:
                target[ticker] = SLICE
            else:
                target[ticker] = 0.0
                failed += 1
        target[DEFENSIVE] = failed * SLICE
        return target
