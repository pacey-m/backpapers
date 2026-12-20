"""December-May vs June-November seasonal in G7 country ETFs.

Paper: Patel, J. B. and Evans, D. A. (2011), "Seasonal Stock Return Patterns
In The Seven Industrialized Nations", Journal of Applied Business Research
19(3). doi:10.19030/jabr.v19i3.2177

Rules (meta.json "rules"):
1. Universe: SPY, EWJ, EWG, EWU, EWC, EWQ, EWI, equal-weighted (1/7 each of
   the gross exposure).
2. At the last session of each month, determine the calendar month of the
   NEXT month (the month in which the position will be held).
3. If the next month is December, January, February, March, April or May:
   set each ETF weight to +1/7 (total +100% long).
4. If the next month is June, July, August, September, October or November:
   set each ETF weight to -1/7 (total -100% short).
5. No other signals, no stops. Remaining capital is cash with no interest.

Implementation notes
* At a month-end decision the "next month" is the calendar month after
  ctx.date's month (December rolls over to January).
* The engine's one forced initial decision (two sessions before the start of
  reporting) is not a month-end. There the position is held for the rest of
  the current month, so the current month is "the month in which the position
  will be held". In practice this is late December, which is long under either
  reading.
* The weights are re-set to exactly +/-1/7 at every month-end, as the rules
  say; between month-ends they drift with prices.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["SPY", "EWJ", "EWG", "EWU", "EWC", "EWQ", "EWI"]
LONG_MONTHS = {12, 1, 2, 3, 4, 5}
SLICE = 1.0 / len(TICKERS)


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        held_month = (month % 12) + 1 if ctx.is_month_end else month
        sign = 1.0 if held_month in LONG_MONTHS else -1.0
        return {t: float(sign * SLICE) for t in self.universe}
