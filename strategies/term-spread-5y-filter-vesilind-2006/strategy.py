"""Five-year Treasuries only when the yield curve is steep (136 bp filter).

Paper: Vesilind, A. (2006), "The profitability of simple trading strategies
exploiting the forward premium bias in foreign exchange markets and the time
premium in yield curves", Eesti Pank Working Paper Series 4/2006.
doi:10.23656/25045520/42006/0090

Rules (meta.json "rules"):
1. Decide once a month, on the last session of each month, using closing values
   up to and including that day. The position chosen is held for the following
   month.
2. Compute the term spread as the 5-year government yield (^FVX close, percent
   per year) minus the short-term rate (^IRX close, percent per year). The paper
   uses the 1-month deposit rate as the short rate; the 13-week T-bill yield
   stands in for it (our choice).
3. If the spread is equal to or greater than 1.36 percentage points (136 basis
   points), hold IEI long at 100% of NAV (position size is our choice).
4. If the spread is below 1.36 percentage points, take the position off and hold
   only cash for the next month. The rule is expected to be out of the market
   most of the time from 2018 on, as the curve has often been flat or inverted.
5. Apply no target, stop-loss or other filter. If a yield is missing on the
   decision date, use its latest earlier value (our choice).

Implementation notes
* ^FVX and ^IRX are quoted in percent, so their difference is compared directly
  with 1.36. Both are signals only and are never traded (weight 0).
* A small tolerance keeps a spread of exactly 1.36 on the "hold" side despite
  floating-point rounding.
* Missing yields are forward-filled within the price window (lookback = 30
  sessions). If either yield has no value there, the strategy stays in cash.
* The engine's forced initial decision is not a month-end; the latest closes are
  used there.
* The order executes at the next session's close (engine convention).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

BOND = "IEI"
LONG_YIELD = "^FVX"
SHORT_YIELD = "^IRX"
MIN_SPREAD = 1.36  # percentage points
TOLERANCE = 1e-9
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["IEI", "^FVX", "^IRX"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        latest = prices[[LONG_YIELD, SHORT_YIELD]].ffill().iloc[-1]
        long_rate = float(latest[LONG_YIELD])
        short_rate = float(latest[SHORT_YIELD])
        if not (math.isfinite(long_rate) and math.isfinite(short_rate)):
            return {BOND: 0.0}
        spread = long_rate - short_rate
        return {BOND: WEIGHT if spread >= MIN_SPREAD - TOLERANCE else 0.0}
