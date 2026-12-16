"""Ramadan low-volatility long Malaysia (EWM).

Paper: Aqil, M., Ali, M. A. and Memon, I. A. (2026), "Impact of Islamic Calendar
Anomalies on Stock Return: A Comparative Study of Selected Countries
(2000-2026)", Insights (Bhalwal) International Journal of Humanities Management
and Social Sciences. doi:10.68156/qypqaf33

Rules (meta.json "rules"):
1. Use a hardcoded table of Ramadan periods (Hijri month 9), because the engine
   has no Hijri calendar. Approximate Gregorian start dates (first day of
   Ramadan): 2017-05-27, 2018-05-16, 2019-05-06, 2020-04-24, 2021-04-13,
   2022-04-02, 2023-03-23, 2024-03-11, 2025-03-01, 2026-02-18, 2027-02-08,
   2028-01-28, 2029-01-16, 2030-01-05, 2030-12-26. Each Ramadan lasts 30
   calendar days from its start date; the last day is start + 29 days.
2. Run on daily rebalancing. On each decision date D, if D falls inside a
   Ramadan period (start <= D <= start + 29 days), the target weight in EWM
   is 1.0.
3. Otherwise the target weight is 0 (cash, earning nothing).
4. Because trades fill at the next session's close, the position is entered
   after the first Ramadan decision date's close and exited after the first
   decision date that falls outside Ramadan.
5. The strategy is expected to be in the market about 8% of the time (about
   30 days a year) and in cash otherwise.

Implementation notes
* Membership is tested on the calendar date of the decision (ctx.date,
  normalised to midnight): start <= D <= start + 29 days, both ends inclusive.
* This is an entry/exit rule, so the strategy returns None ("no change") when
  the held position already matches the target: inside Ramadan while already
  holding EWM, the position is kept (and drifts) rather than re-sized to 1.0
  every session; outside Ramadan while flat, nothing is traded. It trades only
  on entry (weight 1.0) and on exit (weight 0.0).
* Dates after the last table entry's window (2031-01-24) are treated as
  outside Ramadan.
* Only the date is needed; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWM"
WEIGHT = 1.0
RAMADAN_DAYS = 30

RAMADAN_STARTS = [
    pd.Timestamp("2017-05-27"),
    pd.Timestamp("2018-05-16"),
    pd.Timestamp("2019-05-06"),
    pd.Timestamp("2020-04-24"),
    pd.Timestamp("2021-04-13"),
    pd.Timestamp("2022-04-02"),
    pd.Timestamp("2023-03-23"),
    pd.Timestamp("2024-03-11"),
    pd.Timestamp("2025-03-01"),
    pd.Timestamp("2026-02-18"),
    pd.Timestamp("2027-02-08"),
    pd.Timestamp("2028-01-28"),
    pd.Timestamp("2029-01-16"),
    pd.Timestamp("2030-01-05"),
    pd.Timestamp("2030-12-26"),
]


def in_ramadan(date: pd.Timestamp) -> bool:
    d = pd.Timestamp(date)
    if d.tzinfo is not None:
        d = d.tz_localize(None)
    d = d.normalize()
    last_offset = pd.Timedelta(days=RAMADAN_DAYS - 1)
    return any(start <= d <= start + last_offset for start in RAMADAN_STARTS)


class Strategy(BaseStrategy):
    universe = ["EWM"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if in_ramadan(ctx.date):
            return None if held else {TICKER: WEIGHT}
        return {TICKER: 0.0} if held else None
