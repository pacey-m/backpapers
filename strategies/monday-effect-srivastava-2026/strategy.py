"""Avoid-Monday rule on seven equity markets.

Paper: Srivastava, A. (2026), "Monday Blues in Global Stock Markets: An
Empirical Study of Seven Equity Indices from 2021 to 2025", American Scholarly
Journal for Scientific Research. doi:10.68387/asjsr202610041152

Rules (meta.json "rules"):
1. Universe: SPY, EWU, EWQ, EWJ, EWH, INDA and EWA. Each target position is 1/7
   of NAV (equal weight, gross exposure 1, long only).
2. Rebalance daily. Each decision fills at the next session's close.
3. Exit decision: on a decision date that falls on a Thursday, set all target
   weights to 0. The trade fills at Friday's close, so the portfolio holds cash
   from Friday's close to Monday's close and avoids the Monday return.
4. Re-entry decision: on a decision date that falls on a Friday, set every ETF's
   target weight back to 1/7. The trade fills at the next session's close,
   normally Monday's, so the portfolio is long again for Tuesday through Friday.
5. On Monday, Tuesday and Wednesday decision dates, return 'no change'.
6. Holiday handling: use only the weekday of the decision date. If Friday is a
   market holiday, the Thursday exit fills at Monday's close, and the following
   re-entry decision comes on the next Friday. Accept this rare misalignment.
7. Initial state: at the first decision date, set the weights to 1/7 each unless
   the date is a Thursday, in which case set them to 0.
8. Cash earns nothing. No leverage and no shorting.

Implementation notes
* The weekday comes from ctx.date.day_of_week (Monday = 0, Thursday = 3,
  Friday = 4). Prices are not needed for the signal.
* Rule 7 (initial state): the strategy keeps no state, so it cannot tell the
  first decision from later ones. The engine's forced first decision falls two
  sessions before 2018-01-01, i.e. on 2017-12-28, a Thursday, so rule 3 already
  gives the required initial weights of 0, and the Friday rule enters the next
  day. If the first decision were ever a Monday-Wednesday, the portfolio would
  stay in cash until the next Friday decision (simplest stateless reading).
* Weights are plain targets; a re-sent Friday target on an already-invested
  portfolio would only trade the drift back to 1/7.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["SPY", "EWU", "EWQ", "EWJ", "EWH", "INDA", "EWA"]
WEIGHT = 1.0 / 7.0
THURSDAY = 3
FRIDAY = 4


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        weekday = int(ctx.date.day_of_week)
        if weekday == THURSDAY:
            return {t: 0.0 for t in self.universe}
        if weekday == FRIDAY:
            return {t: WEIGHT for t in self.universe}
        return None
