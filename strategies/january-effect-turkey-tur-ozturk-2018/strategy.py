"""January effect on Turkish equities (TUR ETF).

Paper: Öztürk, M. B., Uysal, M., Arslan, H. and Kayhan, T. (2018), "The Impact
of Calendar Anomalies on Stock Return and Volatility: Evidence from Turkish
Stock Market", Ömer Halisdemir Üniversitesi İİBF Dergisi 11(1), 221-238.
doi:10.25287/ohuiibf.381031

Rules (meta.json "rules"):
1. Instrument: TUR only, long-only. Uninvested cash earns nothing.
2. Decisions are taken on the last session of each month (monthly rebalance).
3. On the last session of December, set the TUR weight to 1.0 (the trade fills
   at the next session's close, so the position is effectively held through
   January).
4. On the last session of January, set the TUR weight to 0.0.
5. On the last session of every other month, keep the weight at 0.0.
6. The strategy is in the market for about one month a year and in cash
   otherwise.

Implementation notes
* The weight depends only on the decision date's month: 1.0 if the decision
  falls in December, 0.0 otherwise. With rebalance "M" every decision is a
  month-end, so this is exactly rules 3-5.
* The engine's one forced initial decision (two sessions before 2018-01-01) is
  not a month-end but falls in late December 2017; the same month test applies
  there, so the strategy holds TUR through January 2018 as the rules intend.
* Prices are not used for the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "TUR"
ENTRY_MONTH = 12  # December: hold through January
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["TUR"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_market = ctx.date.month == ENTRY_MONTH
        return {TICKER: WEIGHT if in_market else 0.0}
