"""Regime-dependent yield spread timing of long Treasuries.

Paper: Andreasen, M. M., Engsted, T., Moller, S. V. and Sander, M. (2020),
"The Yield Spread and Bond Return Predictability in Expansions and
Recessions", Review of Financial Studies. doi:10.1093/rfs/hhaa107

Rules (meta.json "rules"):
1. At each month-end, compute spread = ^TNX close minus ^IRX close (both in
   percent yield). Compute med = the median of this spread over the previous
   252 sessions.
2. Regime: recession-like if SPY's close is more than 10% below its highest
   close of the previous 252 sessions. Otherwise the regime is expansion.
3. Expansion regime: target weight +1.0 in TLT if spread > med (steep curve,
   positive slope effect). Otherwise the weight is 0 and the capital stays in
   cash.
4. Recession-like regime: target weight +1.0 in TLT if spread <= med. If
   spread > med, the weight is +0.25 (returns are higher in recessions on
   average, but a rising slope lowers them).
5. The weight on SPY, ^TNX and ^IRX is always 0. No shorts. Hold the target
   weight until the next month-end.
6. Expected to be in cash roughly 30-45% of the time, mostly in expansions
   with a flat curve.

Implementation notes
* "Previous 252 sessions" is read as the 252 sessions before the decision
  date t, excluding t itself, for both the spread median and the SPY high.
  The window passed in is therefore t plus 252 earlier rows (lookback 253).
* ^TNX and ^IRX are Yahoo yield indices quoted in percent (4.25 = 4.25%).
  Both are in the same units and the spread is only compared with its own
  median, so no rescaling is applied.
* Missing yields are forward-filled (the last available value is used on the
  decision date). If the decision-date spread is still missing, or fewer than
  252 earlier sessions exist, the strategy holds cash.
* The engine's forced first decision is not a month-end; the rule is applied
  to the latest close there as well.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
DRAWDOWN = 0.10
FULL = 1.0
REDUCED = 0.25


class Strategy(BaseStrategy):
    universe = ["TLT", "SPY", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {"TLT": 0.0, "SPY": 0.0, "^TNX": 0.0, "^IRX": 0.0}
        if len(prices) < WINDOW + 1:
            return out

        spread = (prices["^TNX"].ffill() - prices["^IRX"].ffill())
        spread_now = float(spread.iloc[-1])
        past = spread.iloc[-(WINDOW + 1):-1].dropna()
        if math.isnan(spread_now) or len(past) == 0:
            return out
        med = float(past.median())

        spy = prices["SPY"].ffill()
        spy_now = float(spy.iloc[-1])
        spy_high = float(spy.iloc[-(WINDOW + 1):-1].max())
        if math.isnan(spy_now) or math.isnan(spy_high) or spy_high <= 0.0:
            return out
        recession = spy_now < (1.0 - DRAWDOWN) * spy_high

        if recession:
            w = FULL if spread_now <= med else REDUCED
        else:
            w = FULL if spread_now > med else 0.0
        out["TLT"] = float(w)
        return out
