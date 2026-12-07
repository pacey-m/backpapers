"""Bitcoin four-year cycle-phase timing.

Paper: Alameddin, C. (2026), "A Rate-Cumulative Valuation Model for Bitcoin,
with a Next-Cycle Forecast and an Out-of-Sample Backtest", Zenodo preprint.
doi:10.5281/zenodo.24349247

Rules (meta.json "rules"):
1. Month index: n = 1 for January 2012, n = 2 for February 2012, and so on,
   so that n = 12*(year - 2012) + month.
2. Cycle factor for month n: V(n) = 4 - 3.5 * sqrt(|sin(0.06955*n + 7.8)|),
   with the sine argument in radians. Its period is about 45 months, with
   peaks near Nov 2013, Sep 2017, Jun 2021, Mar 2025 and Dec 2028.
3. Decide at the last session (last UTC day) of each calendar month. Let n be
   the index of the month that is ending. Compute V(n) and V(n+1).
4. If V(n+1) > V(n), the cycle is rising toward its peak: set the BTC-USD
   weight to 1.0 (100% of NAV) for the coming month.
5. Otherwise the cycle is falling from its peak toward its trough: set the
   BTC-USD weight to 0 and hold cash, which earns nothing.
6. No leverage and no shorting. The signal uses no price history, so the first
   decision is made at the first month-end of the backtest.

Implementation notes
* rebalance = "M": on the crypto calendar the engine calls weights on the last
  UTC day of each month; n comes from ctx.date's year and month.
* The engine's one forced initial decision (two days before the report start,
  i.e. late December 2017) is not a month-end. It is treated like the month-end
  of the same month (same n), which gives exactly the position the first
  month-end decision would set, one day earlier, and keeps the return a plain
  dict of weights.
* The comparison V(n+1) > V(n) is strict; ties go to cash.
* The signal ignores prices, so lookback is minimal (2 days).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

BASE_YEAR = 2012
FREQ = 0.06955
PHASE = 7.8
LEVEL = 4.0
AMPLITUDE = 3.5
LONG_WEIGHT = 1.0


def cycle_factor(n: int) -> float:
    """V(n) = 4 - 3.5 * sqrt(|sin(0.06955*n + 7.8)|), radians."""
    return LEVEL - AMPLITUDE * math.sqrt(abs(math.sin(FREQ * n + PHASE)))


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "M"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n = 12 * (ctx.date.year - BASE_YEAR) + ctx.date.month
        rising = cycle_factor(n + 1) > cycle_factor(n)
        return {"BTC-USD": LONG_WEIGHT if rising else 0.0}
