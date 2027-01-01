"""Equal-weight US momentum and value factor ETF combination.

Paper: Лыгарев М. С., Лыгарев Я. С., Карева М. В. (2026), "Сравнительный анализ
факторных инвестиционных стратегий на глобальных рынках: momentum, value,
quality и low volatility", Региональные проблемы преобразования экономики
12(194). doi:10.26726/rppe2026v12caofi

Rules (meta.json "rules"):
1. The portfolio holds two ETFs with target weights of 50% MTUM (US momentum)
   and 50% VLUE (US value), long only, with no leverage, no short positions and
   no cash.
2. At the last session of each month (monthly schedule, date is our choice),
   reset both weights to 50% each. There is no signal, filter or stop, so the
   portfolio is invested in equities all the time and is never out of the market.

Implementation notes
* The target weights are constant, so no price history is used; lookback = 1.
* Both weights are returned on every decision date, including the engine's forced
  initial decision (which is not a month-end), so any drift is traded back to
  50/50 each month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = ["MTUM", "VLUE"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {ticker: TARGET_WEIGHT for ticker in self.universe}
