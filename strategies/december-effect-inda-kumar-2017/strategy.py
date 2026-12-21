"""December effect in Indian equities via INDA.

Paper: Kumar, H. and Jawa, R. (2017), "Efficient Market Hypothesis and Calendar
Effects: Empirical Evidences from the Indian Stock Markets", SSRN Electronic
Journal, SSRN 2981633.

Rules (meta.json "rules"):
1. Decide at each month-end, the last NYSE session of the month, using the
   calendar month only. No price signal is used.
2. At the last session of November, set the INDA weight to +1.0 (100% of NAV).
3. Keep the weight at +1.0 through the month-end decision for December, then
   set it to 0 at the last session of December.
4. At every other month-end the INDA weight is 0 and the capital sits in cash,
   which earns nothing.
5. No leverage and no short positions. The strategy is invested about 1 month
   in 12, so it is out of the market about 92% of the time.

Implementation notes
* The weight depends only on the decision date's calendar month: +1.0 when it
  is November, 0 otherwise. The November month-end decision therefore buys
  INDA, and the December month-end decision sells it. With the engine's
  one-session execution lag, INDA is bought at the close of the first December
  session and sold at the close of the first January session.
* The engine's one forced first decision falls in late December 2017 (not a
  month-end). Because only the calendar month is used, it gives weight 0, so
  the portfolio starts in cash.
* Prices are not used; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_MONTH = 11  # decision at November's month-end buys; held through December
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        invested = ctx.date.month == ENTRY_MONTH
        return {"INDA": WEIGHT if invested else 0.0}
