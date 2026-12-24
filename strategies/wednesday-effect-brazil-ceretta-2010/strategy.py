"""Brazil Wednesday effect (EWZ).

Paper: Ceretta, P. S. and Vieira, K. M. (2010), "Efeito dia-da-semana no
mercado brasileiro: uma analise sob a otica da liquidez, do retorno e da
volatilidade", REAd Revista Eletronica de Administracao.
https://www.redalyc.org/pdf/4011/401137517002.pdf

Rules (meta.json "rules"):
1. Instrument: EWZ only. The rule is decided each session (rebalance D).
2. Because trades execute at the next session's close, to hold EWZ over the
   Wednesday return (Tuesday close to Wednesday close) the target weight is
   set on Monday and removed on Tuesday.
3. On a decision date that is a Monday, target weight is +1.0 in EWZ; the
   order fills at Tuesday's close.
4. On a decision date that is a Tuesday, target weight is 0; the order fills
   at Wednesday's close, so EWZ is held for the Wednesday session.
5. On decision dates that are Wednesday, Thursday or Friday, target weight is 0.
6. If the Monday is not a session, use the last session before Tuesday so that
   the position is still bought at the close before Wednesday's session. If
   Wednesday is a holiday, the position is held to the next session's close.
7. Expected to be invested about 20% of the time. The rest of the capital sits
   in cash that earns nothing.

Implementation notes
* The decision date's weekday comes from ctx.date (Monday = 0).
* Rule 6 (Monday holiday): on a Friday, the strategy checks whether the next
  Monday is a regular NYSE holiday (New Year's Day, MLK Day, Presidents Day,
  Memorial Day, Juneteenth from 2022, Independence Day, Labor Day, Christmas,
  including Sunday holidays observed on Monday). The NYSE schedule is published
  in advance, so this is not look-ahead. If it is, Friday is the last session
  before Tuesday and the target is +1.0 (the order fills at Tuesday's close).
  Unscheduled closures (e.g. days of mourning) are not anticipated.
* Wednesday holiday: Tuesday's 0 target fills at the next session's close, so
  the position is held to that close, as rule 6 says.
* Tuesday holiday (not covered by the rules; simplest reading): Monday's +1.0
  fills at Wednesday's close and Wednesday's 0 fills at Thursday's close, so
  the Thursday session is held that week.
* Returning 0.0 while already flat trades nothing, so the weights are simply
  returned every session.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWZ"
LONG_WEIGHT = 1.0
MONDAY = 0
FRIDAY = 4


def _is_monday_nyse_holiday(day: pd.Timestamp) -> bool:
    """True if ``day`` (a Monday) is a regular NYSE holiday."""
    m, d, y = day.month, day.day, day.year
    if m == 1 and d in (1, 2):           # New Year's Day (or observed)
        return True
    if m == 1 and 15 <= d <= 21:         # Martin Luther King Jr. Day
        return True
    if m == 2 and 15 <= d <= 21:         # Presidents Day
        return True
    if m == 5 and d >= 25:               # Memorial Day
        return True
    if m == 6 and d in (19, 20) and y >= 2022:  # Juneteenth (or observed)
        return True
    if m == 7 and d in (4, 5):           # Independence Day (or observed)
        return True
    if m == 9 and d <= 7:                # Labor Day
        return True
    if m == 12 and d in (25, 26):        # Christmas (or observed)
        return True
    return False


class Strategy(BaseStrategy):
    universe = ["EWZ"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        date = pd.Timestamp(ctx.date)
        weekday = date.day_of_week
        if weekday == MONDAY:
            return {TICKER: LONG_WEIGHT}
        if weekday == FRIDAY:
            next_monday = date.normalize() + pd.Timedelta(days=3)
            if _is_monday_nyse_holiday(next_monday):
                return {TICKER: LONG_WEIGHT}
        return {TICKER: 0.0}
