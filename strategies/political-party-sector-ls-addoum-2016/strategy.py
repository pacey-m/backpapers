"""Party-in-power industry rotation (long-short sector ETFs).

Paper: Addoum, J. M. and Kumar, A. (2016), "Political Sentiment and Predictable
Returns", Review of Financial Studies. doi:10.1093/rfs/hhw066

Rules (meta.json "rules"):
1. Party in power is a fixed calendar: Republican until 2021-01-20, Democratic
   from 2021-01-20 to 2025-01-20, Republican from 2025-01-20 onward. For dates
   before 2018, use Republican until 2017-01-20 inclusive of the pre-2017
   Democratic term (Democratic from 2009-01-20 to 2017-01-20).
2. At each month-end, determine the party in power on that date.
3. If Republican: hold equal-weight longs of XLE, XLF and XLI totalling +0.5
   (each +0.1667), and equal-weight shorts of XLU, XLV and XLK totalling -0.5
   (each -0.1667).
4. If Democratic: reverse the signs, going long XLU, XLV and XLK and short XLE,
   XLF and XLI, using the same weights.
5. Gross exposure is 1.0, so cash is the remainder. Hold until the next
   month-end; trades execute at the next session's close.

Implementation notes
* Rule 1 is worded ambiguously for pre-2018 dates. Simplest consistent reading,
  following the actual presidential terms it lists: Democratic from 2009-01-20
  up to (not including) 2017-01-20, Republican from 2017-01-20 up to 2021-01-20,
  Democratic from 2021-01-20 up to 2025-01-20, Republican from 2025-01-20 on;
  Republican before 2009-01-20. Each term starts on its inauguration date
  (a decision on 2021-01-20 itself would be Democratic). Only dates from late
  2017 onward are ever used by the backtest.
* The weights are re-sent at every month-end (also at the engine's forced first
  decision, which is not a month-end), restoring the targets after drift.
* Prices are not needed for the signal; lookback is kept minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

REPUBLICAN_FAVORED = ["XLE", "XLF", "XLI"]
DEMOCRATIC_FAVORED = ["XLU", "XLV", "XLK"]
LEG_WEIGHT = 0.5 / 3.0

# (start date of term, party), in chronological order.
TERMS = [
    (pd.Timestamp("2009-01-20"), "D"),
    (pd.Timestamp("2017-01-20"), "R"),
    (pd.Timestamp("2021-01-20"), "D"),
    (pd.Timestamp("2025-01-20"), "R"),
]


def party_on(date: pd.Timestamp) -> str:
    party = "R"  # before 2009-01-20
    day = pd.Timestamp(date).normalize()
    for start, p in TERMS:
        if day >= start:
            party = p
    return party


class Strategy(BaseStrategy):
    universe = ["XLE", "XLF", "XLI", "XLU", "XLV", "XLK"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if party_on(ctx.date) == "R":
            longs, shorts = REPUBLICAN_FAVORED, DEMOCRATIC_FAVORED
        else:
            longs, shorts = DEMOCRATIC_FAVORED, REPUBLICAN_FAVORED
        out = {t: LEG_WEIGHT for t in longs}
        out.update({t: -LEG_WEIGHT for t in shorts})
        return out
