"""Monetary policy direction and equity duration spread.

Paper: Sena, M. J., Ribeiro, R. and Gomes, L. (2026), "Monetary Policy and the
Term Structure of Equity Risk Premia", SSRN working paper. doi:10.2139/ssrn.7797040

Rules (meta.json "rules"):
1. Universe: traded VUG (long-duration proxy) and VTV (short-duration proxy).
   ^IRX is a signal only and always has weight 0.
2. Decide on the last session of each week.
3. Signal: compute d = ^IRX close today minus ^IRX close 63 sessions earlier
   (about 3 months). The yield is quoted in percent. Use the levels as given.
4. If d > 0.10 (tightening, i.e. a rise of more than 10 bp): weight VTV +0.5
   and VUG -0.5.
5. If d < -0.10 (easing): weight VUG +0.5 and VTV -0.5.
6. If |d| <= 0.10: hold no position (all weights 0, cash). Expect to be flat
   roughly a third of the time or more.
7. Gross exposure is 1.0 and net exposure is 0 when invested. Cash earns nothing.

Implementation notes
* d is a difference of yield levels (percentage points), not a return.
* ^IRX is forward-filled before the signal is read, in case of a missing value.
  If the signal still cannot be computed (too little history or NaN), the
  strategy holds no position.
* "63 sessions earlier" is the row 63 rows before the last one, so 64 rows are
  needed; lookback = 70 leaves a margin.
* The target weights are re-sent every week, so positions are reset to exactly
  +0.5/-0.5 at each weekly decision (holdings drift in between).
* The engine's forced first decision is not necessarily a week-end; the same
  rule is applied there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^IRX"
GROWTH = "VUG"
VALUE = "VTV"
LAG = 63
THRESHOLD = 0.10
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["VUG", "VTV", "^IRX"]
    rebalance = "W"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {GROWTH: 0.0, VALUE: 0.0, SIGNAL: 0.0}
        irx = prices[SIGNAL].ffill()
        if len(irx) < LAG + 1:
            return flat
        d = float(irx.iloc[-1]) - float(irx.iloc[-1 - LAG])
        if not math.isfinite(d):
            return flat
        if d > THRESHOLD:
            return {VALUE: LEG, GROWTH: -LEG, SIGNAL: 0.0}
        if d < -THRESHOLD:
            return {GROWTH: LEG, VALUE: -LEG, SIGNAL: 0.0}
        return flat
