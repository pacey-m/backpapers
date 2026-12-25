"""Falling implied volatility timing on gold and oil.

Paper: Van Appel, V. and Maré, E. (2022), "Determining safe retirement
withdrawal rates using forward-looking distributions", South African Journal of
Science 118(3/4). doi:10.17159/sajs.2022/11933
(Applying its falling-volatility signal to gold and oil is an extension; the
paper tests the South African Top 40 index.)

Rules (meta.json "rules"):
1. The portfolio has two slices of 50% each: gold (GLD, signal ^GVZ) and crude
   oil (USO, signal ^OVX).
2. Decide on the last NYSE session of each month.
3. For each volatility index, take its closing value on the decision date (the
   current month-end) and its closing value on the last session of the previous
   calendar month. If an index has no value on one of these sessions, use its
   latest available value on or before that session within the same month.
4. Gold: if the current month-end ^GVZ is strictly below the previous month-end
   ^GVZ, set the GLD weight to 0.5; otherwise set it to 0.
5. Oil: if the current month-end ^OVX is strictly below the previous month-end
   ^OVX, set the USO weight to 0.5; otherwise set it to 0.
6. The two slices are independent. A slice that is not invested stays in cash
   and is not moved to the other asset. There is no short selling or leverage.
7. ^GVZ and ^OVX always have a weight of 0.
8. Each slice is expected to be out of the market roughly half of the time.

Implementation notes
* The current value is the last non-missing index value in the decision date's
  calendar month, and the previous value is the last non-missing value in the
  calendar month before it. If either is missing, that slice is 0.
* The engine's forced initial decision is not a month-end; there the latest
  value of the current month stands in for the month-end value.
* Rule 8 describes the expected behaviour and imposes no constraint.
* lookback = 60 sessions always covers the current and the previous month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.5
SIGNALS = {"GLD": "^GVZ", "USO": "^OVX"}


class Strategy(BaseStrategy):
    universe = ["GLD", "USO", "^GVZ", "^OVX"]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        this_month = ctx.date.to_period("M")
        last_month = this_month - 1

        target = {ticker: 0.0 for ticker in self.universe}
        for asset, index in SIGNALS.items():
            current = prices.loc[months == this_month, index].dropna()
            previous = prices.loc[months == last_month, index].dropna()
            if current.empty or previous.empty:
                continue
            if current.iloc[-1] < previous.iloc[-1]:
                target[asset] = SLICE
        return target
