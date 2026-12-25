"""Halloween season in cyclical commodity futures (long-short).

Paper: Bouman, S. and Jacobsen, B. (2002), "The Halloween Indicator, 'Sell in
May and Go Away': Another Puzzle", American Economic Review 92(5), 1618-1635.
doi:10.1257/000282802762024683
(The paper studies stock indices; applying the calendar rule long-short to
commodity futures is an extension, see meta.json "replication".)

Rules (meta.json "rules"):
1. The universe is six futures: CL=F, BZ=F, HG=F, PL=F, PA=F and SI=F, each
   using the engine's back-adjusted front contract.
2. Decide on the last session of each month; the position chosen then is meant
   to cover the following calendar month.
3. If the decision date falls in October, November, December, January, February
   or March (so the following month is in November to April), the direction is
   long (+1).
4. If the decision date falls in April, May, June, July, August or September
   (so the following month is in May to October), the direction is short (-1).
5. Give each future with an available closing price on the decision date a
   weight of direction / N, where N is the number of such futures (normally 6,
   so +1/6 or -1/6 each). A future without a price gets weight 0.
6. Gross notional exposure is therefore 100% of NAV, with no leverage,
   volatility scaling, stops or other filters. Weights are reset to equal at
   every month-end.
7. The portfolio is always invested: long for about half the year and short for
   the other half.

Implementation notes
* The direction depends only on the calendar month of the decision date. The
  engine's forced initial decision (not a month-end) follows the same rule.
* "Available closing price on the decision date" means a finite value in the
  last row of ``prices``. Earlier prices are never forward-filled.
* Target weights are returned at every decision, so the basket is reset to
  equal weights each month.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_DECISION_MONTHS = (10, 11, 12, 1, 2, 3)


class Strategy(BaseStrategy):
    universe = ["CL=F", "BZ=F", "HG=F", "PL=F", "PA=F", "SI=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        direction = 1.0 if ctx.date.month in LONG_DECISION_MONTHS else -1.0
        close = prices.iloc[-1]
        available = [t for t in self.universe if np.isfinite(close[t])]
        if not available:
            return {t: 0.0 for t in self.universe}
        size = direction / len(available)
        return {t: (size if t in available else 0.0) for t in self.universe}
