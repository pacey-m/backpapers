"""AI/HPC-pivot miners minus pure miners spread.

Paper: Krause, D. (2026), "From Bitcoin Mining to AI Infrastructure: Historical
Equity Returns and Risk-adjusted Performance, 2022-2026", SSRN 7704941.
doi:10.2139/ssrn.7704941

Rules (meta.json "rules"):
1. Long basket: IREN, CIFR, WULF, APLD. Short basket: MARA, RIOT, CLSK, HIVE,
   BTBT.
2. Decision dates are the last session of each month, but weights are reset
   only at quarter-end months (March, June, September, December). In the other
   months, return no change and let positions drift. On the very first decision
   date, set the weights regardless of the month.
3. On a reset date, set each long name to +12.5% of NAV (long side totals 50%)
   and each short name to -10% of NAV (short side totals -50%). Gross exposure
   is 100% and net exposure is 0.
4. Only trade names that have a valid price on the decision date. If a name is
   missing, split its side's 50% equally among the available names on that
   side.
5. No other signal, stop or leverage is used. Trades execute at the next
   session's close under the standard cost model.

Implementation notes
* Strategies keep no state, so "the very first decision date" is detected as a
  decision with no open positions (ctx.holdings empty). This covers the engine's
  forced initial decision, which is usually not a month-end.
* A reset happens when the decision date falls in March, June, September or
  December (or when nothing is held); otherwise ``None`` (no change) is returned.
* A name without a valid (finite, positive) price on the decision date is not
  traded: if it is held it is kept as is (``None``), and its side's 50% is split
  equally among the names on that side that do have a price. If no name on a
  side has a price, that side is left empty.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_BASKET = ["IREN", "CIFR", "WULF", "APLD"]
SHORT_BASKET = ["MARA", "RIOT", "CLSK", "HIVE", "BTBT"]
SIDE_WEIGHT = 0.50
QUARTER_END_MONTHS = (3, 6, 9, 12)


def _valid(price: object) -> bool:
    try:
        value = float(price)
    except (TypeError, ValueError):
        return False
    return math.isfinite(value) and value > 0.0


class Strategy(BaseStrategy):
    universe = LONG_BASKET + SHORT_BASKET
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        first_decision = len(ctx.holdings) == 0
        if not first_decision and ctx.date.month not in QUARTER_END_MONTHS:
            return None

        last = prices.iloc[-1]
        out: dict[str, float | None] = {}
        for basket, sign in ((LONG_BASKET, 1.0), (SHORT_BASKET, -1.0)):
            available = [t for t in basket if t in last.index and _valid(last[t])]
            for t in basket:
                if t in available:
                    out[t] = sign * SIDE_WEIGHT / len(available)
                elif t in ctx.holdings:
                    out[t] = None
        return out
