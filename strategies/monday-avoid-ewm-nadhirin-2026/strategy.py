"""Day-of-the-week timing on Malaysian equities: skip Mondays.

Paper: Muhammad Nadhirin, N. F. S., Mohd Yusoff, Z. Z., Mohd Roslen, S. N.,
Mohd-Rashid, R. and Suryani, A. (2026), "The Architecture of Islamic Capital:
How Screening Frameworks Shape Weekly and Monthly Return Patterns", Zenodo.
doi:10.5281/zenodo.24975815

Rules (meta.json "rules"):
1. Universe: a single ETF, EWM. The rule decides every session using the
   calendar only (no price signal).
2. On each decision date, find the weekday of the date.
3. If the decision date is a Thursday, set the EWM weight to 0. The trade
   fills at Friday's close, so the strategy is flat over the
   Friday-close-to-Monday-close return.
4. If the decision date is a Friday, set the EWM weight to 1.0 (100% of NAV).
   The trade fills at Monday's close.
5. On all other weekdays return 'no change'. The position therefore stays
   fully invested from Monday's close to Friday's close.
6. On the very first decision date, set the weight to 1.0 unless that date is
   a Thursday, in which case set it to 0.
7. No leverage and no shorting. Capital that is not invested stays in cash and
   earns nothing.

Implementation notes
* Weekday from ``ctx.date.day_of_week`` (Monday=0, Thursday=3, Friday=4).
* Holidays are taken as they come (no calendar look-ahead): if Thursday is a
  holiday there is no exit that week; if Friday is a holiday the Thursday exit
  fills on Monday and re-entry waits for the next Friday decision.
* Rule 6 without state: on a Monday/Tuesday/Wednesday the strategy normally
  returns "no change". The first decision is recognised as the case where EWM
  is not held although the calendar says it should be: the most recent
  Thursday/Friday decision in the window whose fill has already happened
  (fill = the next session, at or before the decision date) was a Friday
  entry. Then the weight is set to 1.0. If no such decision is in the window,
  the position is assumed to be invested. A first decision on a Friday gives
  1.0 and on a Thursday 0 by rules 3 and 4 directly. (Edge case: a first
  decision on a Monday right after a Thursday exit whose Friday was a holiday
  returns "no change", which matches the regular schedule.)
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWM"
THURSDAY = 3
FRIDAY = 4
FULL_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 15

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        weekday = ctx.date.day_of_week
        if weekday == THURSDAY:
            return {TICKER: 0.0}
        if weekday == FRIDAY:
            return {TICKER: FULL_WEIGHT}

        # Monday-Wednesday: no change, unless this is the first decision.
        if ctx.holdings.get(TICKER, 0.0) != 0.0:
            return None
        days = prices.index.day_of_week
        should_be_invested = True
        # Decisions at rows 0..n-2 have filled by the decision date (row n-1).
        for i in range(len(days) - 2, -1, -1):
            if days[i] in (THURSDAY, FRIDAY):
                should_be_invested = days[i] == FRIDAY
                break
        if should_be_invested:
            return {TICKER: FULL_WEIGHT}
        return None
