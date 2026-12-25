"""Term spread timing of stocks and corporate bonds.

Paper: Fama, E. F. and French, K. R. (1989), "Business conditions and expected
returns on stocks and bonds", Journal of Financial Economics 25(1), 23-49.
doi:10.1016/0304-405x(89)90095-0

Rules (meta.json "rules"):
1. Rebalance on the last session of each month.
2. Compute the daily term spread as the close of ^TNX (10-year Treasury yield)
   minus the close of ^IRX (13-week T-bill yield), both in percentage points.
   Forward-fill a missing yield from the previous session.
3. Take the term spread on the last session of each month, keeping the most
   recent 30 month-end values including the current one. If fewer than 30 are
   available, use all of them, provided there are at least 24; with fewer than
   24, hold only cash.
4. Compute the median of those month-end values.
5. If the current month-end spread is strictly above the median, hold 50% of NAV
   in SPY and 50% in LQD.
6. Otherwise hold 0% in both and keep everything in cash. ^TNX and ^IRX always
   have weight 0.
7. The strategy is expected to be out of the market about half of the time, and
   it can stay out for long stretches when the curve is flattening or inverted.

Implementation notes
* ^TNX and ^IRX are used as raw yield levels, not returns.
* A month-end value is the last available spread in each calendar month of the
  window. The decision date's spread is the last one, so it is the current
  month-end value. (The engine's one forced initial decision is not a
  month-end; there the latest spread stands in for it.)
* lookback = 660 sessions (about 31 months) always covers 30 month-end values.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_YIELD = "^TNX"
SHORT_YIELD = "^IRX"
MAX_MONTHS = 30
MIN_MONTHS = 24
SLEEVE = 0.50


class Strategy(BaseStrategy):
    universe = ["SPY", "LQD", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in self.universe}

        yields = prices[[LONG_YIELD, SHORT_YIELD]].ffill()
        spread = (yields[LONG_YIELD] - yields[SHORT_YIELD]).dropna()
        month_end = spread.groupby(spread.index.to_period("M")).last().iloc[-MAX_MONTHS:]
        if len(month_end) < MIN_MONTHS:
            return cash

        if float(month_end.iloc[-1]) > float(month_end.median()):
            return {**cash, "SPY": SLEEVE, "LQD": SLEEVE}
        return cash
