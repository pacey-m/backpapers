"""Halloween effect on a developed and emerging country ETF basket.

Paper: Schabek, T. and Castro, H. (2014), "'Sell Not Only in May'. Seasonal
Effects in Emerging and Developed Markets", Dynamic Econometric Models.
doi:10.12775/dem.2017.001

Rules (meta.json "rules"):
1. Universe: the 15 country ETFs listed in instruments, with equal weights
   among them.
2. Decide on the last NYSE session of each month.
3. If the month just ended is October, November, December, January, February
   or March, target weight is 1/15 (6.67%) in each ETF, for 100% gross long.
   These are the months of the November-to-April holding window.
4. If the month just ended is April, May, June, July, August or September,
   hold no positions and keep everything in cash. Cash earns nothing.
5. No leverage and no shorting. The strategy is expected to be in cash about
   50% of the time.

Implementation notes
* "The month just ended" is the calendar month of the decision date ctx.date.
  The engine's one forced initial decision (two sessions before OOS_START, in
  late December) is not a month-end; it uses its own calendar month the same
  way, so it invests (December is in the holding window).
* Orders fill at the next session's close (the engine's execution lag), so the
  basket is bought at the first close of November and sold at the first close
  of May.
* The engine guarantees a price for every ETF on every decision date, so the
  weight is always 1/15. As a safeguard (extraction note), an ETF whose latest
  close is missing is dropped and the others are equal-weighted 1/N.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

IN_MARKET_MONTHS = {10, 11, 12, 1, 2, 3}


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWC", "EWA", "EWQ", "EWP", "EWI",
        "EWH", "EWS", "EWY", "EWT", "EWZ", "EWW", "INDA",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month not in IN_MARKET_MONTHS:
            return {t: 0.0 for t in self.universe}
        last = prices.iloc[-1]
        available = [t for t in self.universe if t in last.index and pd.notna(last[t])]
        if not available:
            return {t: 0.0 for t in self.universe}
        w = 1.0 / len(available)
        return {t: (w if t in available else 0.0) for t in self.universe}
