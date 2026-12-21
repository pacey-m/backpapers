"""Halloween effect in 13 developed country equity markets.

Paper: Magnusson, G. (2020), "Trick or treat? The Halloween effect in stock
markets revisited", Managerial Finance. doi:10.1108/mf-12-2019-0622

Rules (meta.json "rules"):
1. Universe: the 13 country ETFs listed in instruments, each with an equal
   weight of 1/13 when invested.
2. Decide at each month-end session (monthly rebalance).
3. If the decision month is October, November, December, January, February or
   March, set each ETF's target weight to 1/13 (fully invested, no leverage).
   These positions are held through the following month, which is November to
   April.
4. If the decision month is April, May, June, July, August or September, set
   all weights to 0 (cash, earning nothing). This covers May to October.
5. No shorting and no leverage. The strategy is out of the market about half
   of the time (six months a year).
6. Trades fill at the next session's close, as the engine does.

Implementation notes
* The decision month is the calendar month of ctx.date. The engine's one
  forced initial decision (two sessions before OOS_START, in late December) is
  not a month-end; it is treated by its calendar month like any other decision,
  so the portfolio starts invested.
* Following the extraction notes, if an ETF has no price on the decision date
  the invested weight is split equally among the ETFs that do. The engine
  never passes missing prices, so in practice every ETF gets exactly 1/13.
* The weights are re-sent at every invested month-end, so the basket is
  rebalanced back to equal weight each month from October to March, as the
  rules state ("set each ETF's target weight to 1/13").
* Only the latest close is needed, so lookback is small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

INVESTED_MONTHS = {10, 11, 12, 1, 2, 3}
UNIVERSE = [
    "SPY", "EWU", "EWG", "EWJ", "EWQ", "EWI", "EWC",
    "EWA", "EWL", "EWD", "EWN", "EWP", "EWK",
]


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month not in INVESTED_MONTHS:
            return {t: 0.0 for t in self.universe}
        last = prices.iloc[-1]
        priced = [t for t in self.universe if t in last.index and pd.notna(last[t]) and last[t] > 0]
        if not priced:
            return {t: 0.0 for t in self.universe}
        w = 1.0 / len(priced)
        return {t: (w if t in priced else 0.0) for t in self.universe}
