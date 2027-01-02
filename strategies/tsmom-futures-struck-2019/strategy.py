"""12-month long-short time-series momentum on a cross-asset futures portfolio.

Paper: Struck, C. C. and Cheng, E. (2019), "Time-Series Momentum: A Monte Carlo
Approach", The Journal of Financial Data Science. doi:10.3905/jfds.2019.1.012

Rules (meta.json "rules"):
1. Universe: the futures ES=F, ZB=F, ZN=F, GC=F, SI=F, CL=F, RB=F, HO=F, TT=F,
   KT=F, ZW=F, 6E=F, 6J=F, 6B=F, 6S=F, 6C=F and 6A=F. Decide on the last session
   of each month.
2. For each market, measure the cumulative return over the past 12 months: the
   close on the decision date divided by the close on the last session of the
   month 12 months earlier, minus 1. No recent days or months are skipped.
3. Take a long position in a market if its 12-month return is positive, and a
   short position otherwise.
4. Give every market the same absolute weight of 1/N of NAV, where N is the
   number of markets with a full 12-month history on that date (counting only
   those is our choice). There is no volatility scaling, filter or stop, and
   gross exposure is 100% of NAV.
5. Hold the positions for one month and reset them to the new target weights at
   each month-end. Trades execute at the next session's close (our choice of
   timing).

Implementation notes
* A month-end close is the last available close of that calendar month in the
  window. The current one is the latest close up to the decision date.
* A market has a full 12-month history if it has both the current close and a
  positive month-end close for the month 12 months before the decision month.
  Other markets get no position and are not counted in N.
* A return of exactly zero goes short.
* The engine's forced first decision may not fall on a month-end. The latest
  close then stands in for the current month-end close.
* lookback = 280 sessions always reaches the last session of the month 12 months
  earlier.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12


class Strategy(BaseStrategy):
    universe = [
        "ES=F",
        "ZB=F", "ZN=F",
        "GC=F", "SI=F", "CL=F", "RB=F", "HO=F", "TT=F", "KT=F", "ZW=F",
        "6E=F", "6J=F", "6B=F", "6S=F", "6C=F", "6A=F",
    ]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        now_month = ctx.date.to_period("M")
        past_month = now_month - MOMENTUM_MONTHS
        if now_month not in month_end.index or past_month not in month_end.index:
            return {}

        now = month_end.loc[now_month]
        past = month_end.loc[past_month]
        valid = [t for t in self.universe
                 if pd.notna(now[t]) and pd.notna(past[t]) and past[t] > 0.0]
        if not valid:
            return {}

        size = 1.0 / len(valid)
        return {t: (size if now[t] / past[t] - 1.0 > 0.0 else -size) for t in valid}
