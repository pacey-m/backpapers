"""Monetary policy timing: stay out of equities when short rates are rising.

Paper: Maio, P. F. (2013), "Don't Fight the Fed!", Review of Finance.
doi:10.1093/rof/rft005

Rules (meta.json "rules"):
1. At each month-end, take the last close of ^IRX (13-week T-bill yield, in
   percent) for each of the last 13 month-ends.
2. Compute the detrended rate as the current month-end ^IRX minus the average
   of the 12 prior month-end ^IRX values (current month excluded).
3. If the detrended rate is at or below 0 (policy easing or stable), set the
   SPY weight to +1.0.
4. If the detrended rate is above 0 (policy tightening), set the SPY weight to
   0 and hold cash.
5. The weight of ^IRX is always 0.
6. Trades execute at the next session's close (handled by the engine).
7. Expected to be out of the market roughly 35-45% of the time, mostly during
   rate-hike cycles. This is an expectation, not a rule, so there is no code
   for it.

Implementation notes
* Month-end values are the last non-NaN ^IRX close of each calendar month in
  the window. ``groupby(...).last()`` skips NaN, which drops missing days and
  carries the latest valid value to the month-end. The decision date's close
  is the last row, so it is the "current month-end" value.
* The engine's one forced first decision, two sessions before OOS_START, is
  not a month-end. There the latest close stands in for the current month-end,
  and the 12 prior calendar month-ends are used as the average.
* If fewer than 13 month-end values are available, the strategy holds cash
  (SPY weight 0), as the extraction notes ask.
* lookback = 300 sessions (about 14 months), so the window always holds the
  current month plus at least 12 complete prior months. A month that is only
  partly in the window, at its start, still ends inside the window, so its
  last value is its true month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RATE = "^IRX"
ASSET = "SPY"
PRIOR_MONTHS = 12
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^IRX"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rate = prices[RATE]
        month_end = rate.groupby(rate.index.to_period("M")).last().dropna()
        if len(month_end) < PRIOR_MONTHS + 1:
            return {ASSET: 0.0, RATE: 0.0}
        current = float(month_end.iloc[-1])
        prior_avg = float(month_end.iloc[-(PRIOR_MONTHS + 1):-1].mean())
        detrended = current - prior_avg
        spy_weight = LONG_WEIGHT if detrended <= 0.0 else 0.0
        return {ASSET: spy_weight, RATE: 0.0}
