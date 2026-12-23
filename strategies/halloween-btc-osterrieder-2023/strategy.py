"""Halloween effect on Bitcoin (long November-April).

Paper: Osterrieder, J. R. and Seigne, M. (2023), "Unraveling market mysteries:
a comprehensive review of financial anomalies and puzzles", Open Research
Europe. doi:10.12688/openreseurope.16436.1

Rules (meta.json "rules"):
1. Decisions are made on the last UTC calendar day of each month (monthly
   rebalance).
2. On the last day of October, set the BTC-USD weight to +1.0 (fully long).
3. Keep the weight at +1.0 on the month-end decisions of November through March.
4. On the last day of April, set the BTC-USD weight to 0 (cash, earning nothing).
5. Keep the weight at 0 on the month-end decisions of May through September.
6. Each month-end weight is therefore +1.0 if the decision month is October
   through March, and 0 if it is April through September.
7. No shorting and no leverage. The strategy is expected to be out of the
   market about half the time (May to October).

Implementation notes
* Crypto runs on the 24/7 calendar, so rebalance "M" decides on the last UTC
  calendar day of each month. The order fills at the next day's close (the
  engine's execution lag), i.e. on the first day of the following month.
* The weight depends only on the month of the decision date (rule 6). The
  engine's one forced first decision is not a month-end; the same rule is
  applied to its month (the simplest reading).
* With a single asset at +1.0 and no cash, holdings do not drift, so
  re-sending +1.0 each winter month-end trades nothing material.
* Prices are not used for the signal; lookback is kept minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
LONG_MONTHS = {10, 11, 12, 1, 2, 3}
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "M"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        return {TICKER: LONG_WEIGHT if month in LONG_MONTHS else 0.0}
