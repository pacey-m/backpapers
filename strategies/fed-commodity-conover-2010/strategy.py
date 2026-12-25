"""Commodities only when monetary policy is tightening.

Paper: Conover, C. M., Jensen, G. R., Johnson, R. R. and Mercer, J. M. (2010),
"Is Now the Time to Add Commodities to Your Portfolio?", The Journal of
Investing 19(3). doi:10.3905/joi.2010.19.3.010

Rules (meta.json "rules"):
1. At each month-end, take all daily closes of ^IRX (a yield in percent) in the
   available history up to that date, and average them within each calendar
   month, including the month just ending. This gives one value per month.
2. Classify the monetary regime by walking through these monthly values from
   oldest to newest, starting with no regime, and keeping a running low and a
   running high that both begin at the first value.
3. While there is no regime: update the running low and high with each value.
   If the value is at least 0.25 percentage points above the running low, the
   regime becomes restrictive and the running high is reset to this value.
   Otherwise, if it is at least 0.25 points below the running high, the regime
   becomes expansive and the running low is reset to this value.
4. While the regime is restrictive: raise the running high to the value if the
   value is higher. If the value is at least 0.25 points below the running
   high, switch to expansive and set the running low to this value.
5. While the regime is expansive: lower the running low to the value if the
   value is lower. If the value is at least 0.25 points above the running low,
   switch to restrictive and set the running high to this value.
6. If the regime after the latest month is restrictive, hold 100% of NAV in
   GSG. If it is expansive, or no regime has been established, hold 0% (all
   cash).
7. ^IRX always has zero weight. The rule is re-evaluated monthly and is
   expected to be out of the market roughly half of the time, depending on the
   rate cycle.

Implementation notes
* "Available history" is the price window passed by the engine (lookback = 700
  sessions). The first visible month may be partial; its average is used as is.
* Missing ^IRX values are dropped before averaging. Zero or negative yields are
  valid values.
* The 0.25-point comparisons allow a tiny tolerance for floating-point error.
* On the engine's forced initial decision (not a month-end), the average of the
  current month to date stands in for the latest month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ASSET = "GSG"
SIGNAL = "^IRX"
THRESHOLD = 0.25
TOLERANCE = 1e-9
RESTRICTIVE = "restrictive"
EXPANSIVE = "expansive"


def _regime(values: list[float]) -> str | None:
    """Monetary regime after walking through the monthly yields, oldest first."""
    if not values:
        return None
    trigger = THRESHOLD - TOLERANCE
    regime = None
    low = high = values[0]
    for value in values:
        if regime is None:
            low = min(low, value)
            high = max(high, value)
            if value - low >= trigger:
                regime = RESTRICTIVE
                high = value
            elif high - value >= trigger:
                regime = EXPANSIVE
                low = value
        elif regime == RESTRICTIVE:
            high = max(high, value)
            if high - value >= trigger:
                regime = EXPANSIVE
                low = value
        else:
            low = min(low, value)
            if value - low >= trigger:
                regime = RESTRICTIVE
                high = value
    return regime


class Strategy(BaseStrategy):
    universe = ["GSG", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        yields = prices[SIGNAL].dropna()
        monthly = yields.groupby(yields.index.to_period("M")).mean()
        regime = _regime([float(v) for v in monthly])
        return {ASSET: 1.0 if regime == RESTRICTIVE else 0.0, SIGNAL: 0.0}
