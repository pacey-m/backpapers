"""Intra-quarter months on E-mini S&P 500 futures.

Paper: Alves, C. F. F. (2014), "Evidence for the seasonality of European equity
fund performance", Applied Economics Letters. doi:10.1080/13504851.2014.914137

Rules (meta.json "rules"):
1. Decision at each month-end session (monthly rebalance); the trade fills at
   the next session's close.
2. If the month that just ended is January, February, April, May, July, August,
   October or November, the coming month is month 2 or 3 of a quarter: target
   weight +1.0 in ES=F.
3. If the month that just ended is March, June, September or December, the
   coming month is month 1 of a quarter: target weight 0 (flat, cash earns
   nothing).
4. Never short. Expected exposure is about two thirds of the time, so the
   strategy is flat about one third of the time.

Implementation notes
* "The month that just ended" is the calendar month of the decision date
  ctx.date (a month-end session). The engine's one forced initial decision, two
  sessions before OOS_START, falls in late December, which is not a month-end;
  its calendar month is used the same way (December, so flat until the next
  decision), which matches the rule since January is month 1 of a quarter.
* The signal uses the calendar only; prices are not needed beyond the
  engine's requirement of a window. Futures rolls are handled by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
LONG_WEIGHT = 1.0
# Months whose end is followed by month 2 or 3 of a calendar quarter.
LONG_AFTER_MONTHS = {1, 2, 4, 5, 7, 8, 10, 11}


class Strategy(BaseStrategy):
    universe = ["ES=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        weight = LONG_WEIGHT if month in LONG_AFTER_MONTHS else 0.0
        return {TICKER: float(weight)}
