"""Seasonal Affective Disorder daylight calendar rule.

Paper: Murgea, A. (2016), "Seasonal affective disorder and the Romanian stock
market", Economic Research-Ekonomska Istrazivanja.
doi:10.1080/1331677x.2016.1164924

Rules (meta.json "rules"):
1. Decide each session using the calendar date of the decision day. Orders fill
   at the next session's close under the engine's standard execution.
2. Autumn window: from 23 September to 20 December inclusive, target weight in
   SPY is -1.0 (short).
3. Winter window: from 21 December to 20 March inclusive, target weight in SPY
   is +1.0 (long).
4. At all other dates (21 March to 22 September), the weight is 0 and the
   capital stays in cash.
5. The strategy is long about 25% of the year, short about 25% and flat about
   50%. Costs are charged on each switch, roughly 4 per year.

Implementation notes
* The window is read from (month, day) of ctx.date, the decision date.
* Rule 5 says costs are paid only at the switches (about 4 a year), so the
  position is traded only when the target side differs from the side held in
  ctx.holdings (long / short / flat). Otherwise the strategy returns None and
  the position is kept, drifting with SPY's price, instead of being
  re-balanced back to exactly +/-1.0 every session. This is the simplest
  reading consistent with rule 5; the extraction note "return the target
  weight every day" would add a small daily rebalancing trade the rules do
  not describe.
* The first decision (holdings empty) trades straight into the current
  window's target.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
SHORT_WEIGHT = -1.0
LONG_WEIGHT = 1.0


def _target(date: pd.Timestamp) -> float:
    md = (date.month, date.day)
    if (9, 23) <= md <= (12, 20):
        return SHORT_WEIGHT
    if md >= (12, 21) or md <= (3, 20):
        return LONG_WEIGHT
    return 0.0


def _side(weight: float) -> int:
    if weight > 0.0:
        return 1
    if weight < 0.0:
        return -1
    return 0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = _target(ctx.date)
        held = float(ctx.holdings.get(TICKER, 0.0))
        if _side(held) == _side(target):
            return None
        return {TICKER: float(target)}
