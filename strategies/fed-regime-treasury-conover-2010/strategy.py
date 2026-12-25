"""Monetary policy regime timing of long Treasuries.

Paper: Conover, C. M., Jensen, G. R., Johnson, R. R. and Mercer, J. M. (2010),
"Is Now the Time to Add Commodities to Your Portfolio?", The Journal of
Investing 19(3). doi:10.3905/joi.2010.19.3.010

This bond rule is an extension of the paper's monetary-conditions signal, not a
rule the paper tests (see meta.json "replication").

Rules (meta.json "rules"):
1. Evaluate on the last session of each month.
2. From the daily closes of ^IRX (13-week T-bill yield, in percentage points) up
   to the decision date, take the last available close of each calendar month,
   forward-filling missing days. The current month's value is the close on the
   decision date.
3. For every month-end m in the available history that has a month-end six
   months earlier, compute change(m) = yield(m) minus yield(m - 6 months).
4. A month-end gives a tightening signal if change(m) >= +0.25 percentage
   points, an easing signal if change(m) <= -0.25 percentage points, and no
   signal otherwise.
5. The current regime is the most recent signal at or before the decision date.
   A month without a signal therefore keeps the previous regime.
6. In an easing regime, set the TLT weight to +1.0 (100% of NAV long).
7. In a tightening regime, set the TLT weight to -1.0 (100% of NAV short).
8. If no month-end in the available history has given a signal, hold no position
   (TLT weight 0).
9. The weight of ^IRX is always 0.

Implementation notes
* "Available history" is the window passed in: lookback = 700 sessions. The
  regime is recomputed from that window on every call; no state is kept.
* Missing ^IRX days are forward-filled. "Six months earlier" is six entries back
  in the monthly series. The first month in the window may be partial, but its
  last close is still its month-end value.
* The yield may be zero or negative; it is not filtered.
* The threshold comparisons allow a 1e-9 tolerance for floating-point error.
* The engine's one forced initial decision is not a month-end; there the close on
  the decision date stands in as the current month's value.
* If TLT has no price on the decision date, its weight is 0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

BOND = "TLT"
SIGNAL = "^IRX"
CHANGE_MONTHS = 6
THRESHOLD = 0.25
TOLERANCE = 1e-9
EXPOSURE = 1.0


class Strategy(BaseStrategy):
    universe = ["TLT", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {BOND: 0.0, SIGNAL: 0.0}
        if pd.isna(prices[BOND].iloc[-1]):
            return flat

        yields = prices[SIGNAL].ffill().dropna()
        month_end = yields.groupby(yields.index.to_period("M")).last()
        change = month_end.diff(CHANGE_MONTHS).dropna()

        tightening = change >= THRESHOLD - TOLERANCE
        easing = change <= -THRESHOLD + TOLERANCE
        signals = change[tightening | easing]
        if signals.empty:
            return flat

        weight = -EXPOSURE if signals.iloc[-1] > 0.0 else EXPOSURE
        return {BOND: weight, SIGNAL: 0.0}
