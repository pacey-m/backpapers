"""Ramadan effect in Turkey, Malaysia and Indonesia equities.

Paper: Chowdhry, M. A. (2026), "Did the Ramadan Effect Survive Its Own
Discovery? Out-of-Sample Evidence from Turkey, Malaysia, Indonesia and the
United States, 1990-2026", SSRN working paper. doi:10.2139/ssrn.7706198

Rules (meta.json "rules"):
1. Universe: TUR, EWM and EIDO. Outside the Ramadan window all weights are 0
   and the capital sits in uninvested cash.
2. The code contains a fixed table of Gregorian Ramadan dates: the first day of
   Ramadan and the last day of Ramadan, i.e. the day before Eid al-Fitr. The
   dates follow the astronomical / Umm al-Qura calendar:
3. 2015-06-18..2015-07-16; 2016-06-06..2016-07-05; 2017-05-27..2017-06-24;
   2018-05-16..2018-06-14; 2019-05-06..2019-06-03; 2020-04-24..2020-05-23;
   2021-04-13..2021-05-12; 2022-04-02..2022-05-01; 2023-03-23..2023-04-20;
   2024-03-11..2024-04-09; 2025-03-01..2025-03-29; 2026-02-18..2026-03-19;
   2027-02-08..2027-03-09; 2028-01-28..2028-02-25; 2029-01-16..2029-02-13;
   2030-01-06..2030-02-04.
4. For each Ramadan, define the entry day E as the last weekday (Mon-Fri)
   strictly before the first day of Ramadan. Define the exit day X as the last
   weekday on or before the last day of Ramadan.
5. Rebalance daily. On each decision date t, let n be the next weekday after t;
   this approximates the session at whose close the order fills.
6. If E <= n < X for some Ramadan in the table, the target weights are 1/3 each
   in TUR, EWM and EIDO, so the basket is bought at the close of E and held
   through Ramadan.
7. Otherwise all target weights are 0, so the basket is sold at the close of X
   and the strategy stays flat until the next Ramadan.
8. Return 'no change' on days when the target equals the current holdings. Do
   not rebalance back to equal weights inside the window.

Implementation notes
* "Target equals current holdings" is read as a state comparison: when the
  target is the basket and all three ETFs are already held, return None (no
  drift rebalancing); when the target is flat and nothing is held, return None.
  Otherwise the full target is sent (1/3 each, or all zeros).
* If the first decision already falls inside a window, the basket is bought
  immediately.
* Weekdays ignore exchange holidays (as stated in the deviations). Prices are
  not used by the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["TUR", "EWM", "EIDO"]
WEIGHT = 1.0 / 3.0

RAMADAN = [
    ("2015-06-18", "2015-07-16"),
    ("2016-06-06", "2016-07-05"),
    ("2017-05-27", "2017-06-24"),
    ("2018-05-16", "2018-06-14"),
    ("2019-05-06", "2019-06-03"),
    ("2020-04-24", "2020-05-23"),
    ("2021-04-13", "2021-05-12"),
    ("2022-04-02", "2022-05-01"),
    ("2023-03-23", "2023-04-20"),
    ("2024-03-11", "2024-04-09"),
    ("2025-03-01", "2025-03-29"),
    ("2026-02-18", "2026-03-19"),
    ("2027-02-08", "2027-03-09"),
    ("2028-01-28", "2028-02-25"),
    ("2029-01-16", "2029-02-13"),
    ("2030-01-06", "2030-02-04"),
]

ONE_DAY = pd.Timedelta(days=1)


def _last_weekday_on_or_before(day: pd.Timestamp) -> pd.Timestamp:
    while day.day_of_week >= 5:
        day = day - ONE_DAY
    return day


def _next_weekday_after(day: pd.Timestamp) -> pd.Timestamp:
    day = day + ONE_DAY
    while day.day_of_week >= 5:
        day = day + ONE_DAY
    return day


# (E, X) per Ramadan: E = last weekday strictly before the first day,
# X = last weekday on or before the last day.
WINDOWS = tuple(
    (
        _last_weekday_on_or_before(pd.Timestamp(start) - ONE_DAY),
        _last_weekday_on_or_before(pd.Timestamp(end)),
    )
    for start, end in RAMADAN
)


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = pd.Timestamp(ctx.date).tz_localize(None).normalize() if pd.Timestamp(ctx.date).tz is not None \
            else pd.Timestamp(ctx.date).normalize()
        n = _next_weekday_after(t)
        in_window = any(e <= n < x for e, x in WINDOWS)

        held = {tk for tk, w in ctx.holdings.items() if tk in TICKERS and w != 0.0}
        if in_window:
            if held == set(TICKERS):
                return None
            return {tk: WEIGHT for tk in TICKERS}
        if not held:
            return None
        return {tk: 0.0 for tk in TICKERS}
