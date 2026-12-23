"""Dekansho-bushi: long Japan in H1, short in H2.

Paper: Sakakibara, S., Yamasaki, T. and Okada, K. (2013), "The Calendar
Structure of the Japanese Stock Market: The 'Sell in May Effect' versus the
'Dekansho-bushi Effect'", International Review of Finance.
doi:10.1111/irfi.12003

Rules (meta.json "rules"):
1. Decide on the last NYSE session of each month.
2. The position held during the next month is set by that month: if the next
   calendar month is January to June, target weight in EWJ is +1.0.
3. If the next calendar month is July to December, target weight in EWJ is
   -1.0 (short).
4. So the decision on the last session of December goes long, and the decision
   at the end of June goes short.
5. No other signals, no stops. The strategy is always invested, long half the
   year and short half the year.

Implementation notes
* On a month-end decision the target month is the following calendar month
  (current month % 12 + 1), because the trade executes in that month.
* The engine's one forced initial decision is not a month-end. There the
  position is held for the rest of the current month, so (simplest reading of
  rule 2) the current calendar month sets the sign; the next month-end
  decision then applies the regular rule.
* The weight is the same at every month-end within a half-year, so the engine
  only trades when the sign flips (end of June and end of December) plus the
  small re-sizing trades of a monthly rebalance to +/-1.0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWJ"
LONG_MONTHS = range(1, 7)   # January to June
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        target_month = month % 12 + 1 if ctx.is_month_end else month
        sign = 1.0 if target_month in LONG_MONTHS else -1.0
        return {TICKER: sign * WEIGHT}
