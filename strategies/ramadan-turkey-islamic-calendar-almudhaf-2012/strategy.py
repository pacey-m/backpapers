"""Islamic calendar: long Turkey during Ramadan.

Paper: Almudhaf, F. W. (2012), "The Islamic Calendar Effects: Evidence from
Twelve Stock Markets", SSRN Electronic Journal, SSRN 2131202.

Rules (meta.json "rules"):
1. Universe: TUR only. Decide daily (D).
2. Define Ramadan as the 9th month of the Islamic calendar. Use the tabular
   (arithmetic) Islamic calendar, or this table for 2018-2026 (start to end,
   inclusive): 2018 May 16-Jun 14; 2019 May 6-Jun 4; 2020 Apr 24-May 23;
   2021 Apr 13-May 12; 2022 Apr 2-May 1; 2023 Mar 23-Apr 20; 2024 Mar 11-Apr 9;
   2025 Mar 1-Mar 29; 2026 Feb 18-Mar 19. For other years, derive the dates
   from the tabular calendar.
3. On a decision date that falls inside Ramadan (first day through last day),
   target weight in TUR = +1.0. Because execution is at the next close, decide
   on the session before the first Ramadan day so that the position is held
   from the first Ramadan session. If that is awkward, use the first session on
   or after the start date.
4. On every other date, target weight = 0 and the capital stays in cash,
   earning nothing.
5. No shorting and no leverage. Expect to be out of the market roughly 92% of
   the time.

Implementation notes
* Ramadan dates: the table above for 2018-2026, plus 2017 May 27-Jun 24 (from
  the extraction notes). Ramadans starting in any other Gregorian year come
  from the tabular Islamic calendar (Ramadan 1 = Islamic day
  1 + ceil(29.5 * 8) + 354 * (year - 1) + floor((3 + 11 * year) / 30) from the
  epoch; Ramadan has 30 days in the tabular calendar).
* Target weight is +1.0 when the decision date t is inside Ramadan, or when t
  is the last session before the start date. "Last session before the start"
  is detected as: t is before the start and the next weekday after t is on or
  after the start. The strategy cannot see the NYSE holiday calendar, so if an
  exchange holiday falls between t and the start, the entry slips to the first
  session on or after the start (the fallback allowed by rule 3).
* Rule 4 is read literally: the decision on the last Ramadan session is still
  +1.0; the first decision after Ramadan sets 0, which executes at the next
  session's close.
* To avoid needless trades, the strategy returns None (no change) when the
  current holding already matches the target.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "TUR"
WEIGHT = 1.0

# Explicit table (start, end), inclusive.
RAMADAN_TABLE = [
    ("2017-05-27", "2017-06-24"),
    ("2018-05-16", "2018-06-14"),
    ("2019-05-06", "2019-06-04"),
    ("2020-04-24", "2020-05-23"),
    ("2021-04-13", "2021-05-12"),
    ("2022-04-02", "2022-05-01"),
    ("2023-03-23", "2023-04-20"),
    ("2024-03-11", "2024-04-09"),
    ("2025-03-01", "2025-03-29"),
    ("2026-02-18", "2026-03-19"),
]
TABLE_FIRST_YEAR = 2017
TABLE_LAST_YEAR = 2026
TABULAR_YEARS = range(1425, 1501)  # Islamic years, about 2004 to 2077
RAMADAN_DAYS_TABULAR = 30
JD_2000_01_01 = 2451544.5
ISLAMIC_EPOCH_JD = 1948439.5


def _tabular_ramadan_start(islamic_year: int) -> pd.Timestamp:
    """Gregorian date of 1 Ramadan in the tabular Islamic calendar."""
    jd = (1 + math.ceil(29.5 * 8) + (islamic_year - 1) * 354
          + math.floor((3 + 11 * islamic_year) / 30) + ISLAMIC_EPOCH_JD - 1)
    return pd.Timestamp("2000-01-01") + pd.Timedelta(days=int(round(jd - JD_2000_01_01)))


def _build_windows() -> tuple[tuple[pd.Timestamp, pd.Timestamp], ...]:
    windows = [(pd.Timestamp(s), pd.Timestamp(e)) for s, e in RAMADAN_TABLE]
    for iy in TABULAR_YEARS:
        start = _tabular_ramadan_start(iy)
        if TABLE_FIRST_YEAR <= start.year <= TABLE_LAST_YEAR:
            continue
        windows.append((start, start + pd.Timedelta(days=RAMADAN_DAYS_TABULAR - 1)))
    return tuple(sorted(windows))


RAMADAN_WINDOWS = _build_windows()


def _target(d: pd.Timestamp) -> float:
    next_weekday = d + pd.offsets.BDay(1)
    for start, end in RAMADAN_WINDOWS:
        if start <= d <= end:
            return WEIGHT
        if d < start <= next_weekday:
            return WEIGHT
    return 0.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        d = pd.Timestamp(ctx.date)
        if d.tzinfo is not None:
            d = d.tz_localize(None)
        d = d.normalize()
        target = _target(d)
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if (target > 0.0) == held:
            return None
        return {TICKER: float(target)}
