"""January-only long Bitcoin (a crypto test of the January effect).

Paper: Ratrini, G. A. and Suartana, I. W. (2021), "January Effect di Indonesia
Periode 2017 - 2019", E-Jurnal Akuntansi 31(3), 756-768.
doi:10.24843/eja.2021.v31.i03.p18

Rules (meta.json "rules"):
1. Instrument: BTC-USD only, on the 24/7 crypto calendar. Rebalance monthly,
   deciding on the last UTC day of each month.
2. On the last day of December, set the target weight of BTC-USD to +1.0
   (fully long, no leverage).
3. On the last day of January, set the target weight to 0 (cash).
4. On the last day of every other month, set the target weight to 0 (cash),
   which is already the state during February to November.
5. Orders fill at the next session's close, so the position is effectively held
   from the close of 1 January to the close of 1 February.
6. The position is never short and never levered. Cash earns nothing. The
   strategy is expected to be out of the market about 11 months of every 12.

Implementation notes
* The weight is 1.0 only when the decision date is the last day of December
  (ctx.is_month_end and month 12); every other decision returns 0.0.
* The engine's one forced initial decision (two days before OOS_START, here
  30 December 2017) is not a month-end. Under the rules the portfolio is in cash
  until the 31 December decision, so that forced decision returns 0.0 and the
  January position is opened by the regular 31 December decision.
* The rule uses no price history, so lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
ENTRY_MONTH = 12  # decide long on the last day of December
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        go_long = ctx.is_month_end and ctx.date.month == ENTRY_MONTH
        return {TICKER: LONG_WEIGHT if go_long else 0.0}
