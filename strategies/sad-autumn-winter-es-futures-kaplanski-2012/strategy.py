"""Autumn winter-blues seasonal on equity index futures.

Paper: Kaplanski, G., Levy, H., Veld, C. and Veld-Merkoulova, Y. V. (2012),
"Do Happy People Make Optimistic Investors?", Journal of Financial and
Quantitative Analysis. doi:10.1017/s0022109014000416

Rules (meta.json "rules"):
1. Trade only ES=F, using the position on each daily decision date; the order
   executes at the next session's close.
2. Autumn window: from September 23 through December 20 inclusive, target
   weight is -0.5 (short).
3. Recovery window: from December 21 through March 20 inclusive, target weight
   is +1.0 (long).
4. From March 21 through September 22, target weight is 0 (flat).
5. Decide the weight for each calendar date from the decision date's month and
   day, then return it daily; there are no other filters.
6. The strategy is in the market about 6 of 12 months and flat for the rest.

Implementation notes
* Season boundaries are fixed calendar dates (month/day) taken from ctx.date,
  not astronomical equinoxes or solstices.
* Rule 5 is read literally: the target weight is returned on every session, so
  the position is reset to its exact target weight each day (drift from price
  moves is traded back daily). Flat means weight 0.
* The first (forced) decision simply gets the weight for its date.
* Prices are not needed for the signal; lookback is kept minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
AUTUMN_WEIGHT = -0.5
RECOVERY_WEIGHT = 1.0
FLAT_WEIGHT = 0.0

AUTUMN_START = (9, 23)    # September 23
AUTUMN_END = (12, 20)     # December 20
RECOVERY_START = (12, 21) # December 21
RECOVERY_END = (3, 20)    # March 20


def target_weight(date: pd.Timestamp) -> float:
    md = (int(date.month), int(date.day))
    if AUTUMN_START <= md <= AUTUMN_END:
        return AUTUMN_WEIGHT
    if md >= RECOVERY_START or md <= RECOVERY_END:
        return RECOVERY_WEIGHT
    return FLAT_WEIGHT


class Strategy(BaseStrategy):
    universe = ["ES=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {TICKER: float(target_weight(ctx.date))}
