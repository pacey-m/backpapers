"""Post-Eid rebound in Turkish equities (Islamic calendar).

Paper: Aqil, M., Ali, M. A. and Memon, I. A. (2026), "Impact of Islamic
Calendar Anomalies on Stock Return: A Comparative Study of Selected Countries
(2000-2026)", Insights (Bhalwal) International Journal of Humanities
Management and Social Sciences. doi:10.68156/qypqaf33

Rules (meta.json "rules"):
1. Compute the Hijri date for each decision date with the arithmetic (tabular,
   civil) Islamic calendar: Julian day number JDN = Gregorian JDN; days since
   epoch = JDN - 1948440 (1 Muharram 1 AH); 30-year cycle with leap years 2, 5,
   7, 10, 13, 16, 18, 21, 24, 26, 29, odd months having 30 days, even months
   29 days, month 12 having 30 days in leap years. Month 10 is Shawwal.
2. On each session close, if the Hijri month is 10 (Shawwal) and the Hijri day
   is between 1 and 10 inclusive, the target weight of TUR is +1.0; otherwise
   the target weight is 0 (cash).
3. Rebalance daily. Trades execute at the next session close per the engine,
   so the position is entered one session after the signal first appears and
   exited one session after it ends.
4. Expected to be out of the market about 95-97% of the time. No shorting and
   no leverage.

Implementation notes
* The Hijri date is computed from ctx.date (the decision session) with pure
  integer arithmetic: Gregorian date -> JDN -> days since 1948440 -> 30-year
  cycles of 10631 days -> year in cycle -> month and day.
* Check: this gives 1 Shawwal 1445 = 2024-04-11 (moon sighting: 2024-04-10),
  within the 1-2 day tolerance of the tabular calendar noted in meta.
* Entry/exit form: while the window is open and TUR is already held, return
  None (keep the position, no daily re-sizing to exactly 1.0 as it drifts);
  while it is closed and nothing is held, return None. Otherwise send the
  target (1.0 on entry, 0.0 on exit). The position is therefore entered at a
  weight of 1.0 and held until the window ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "TUR"
HIJRI_EPOCH_JDN = 1948440      # 1 Muharram 1 AH (civil epoch)
CYCLE_DAYS = 10631             # days in a 30-year tabular cycle
LEAP_YEARS = {2, 5, 7, 10, 13, 16, 18, 21, 24, 26, 29}
SHAWWAL = 10
FIRST_DAY = 1
LAST_DAY = 10
WEIGHT = 1.0


def gregorian_to_jdn(year: int, month: int, day: int) -> int:
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045


def hijri_month_day(year: int, month: int, day: int) -> tuple[int, int]:
    """Tabular (civil) Hijri month and day for a Gregorian date."""
    n = gregorian_to_jdn(year, month, day) - HIJRI_EPOCH_JDN
    rem = n % CYCLE_DAYS
    leap = False
    for cycle_year in range(1, 31):
        leap = cycle_year in LEAP_YEARS
        year_len = 355 if leap else 354
        if rem < year_len:
            break
        rem -= year_len
    for h_month in range(1, 13):
        if h_month == 12:
            month_len = 30 if leap else 29
        else:
            month_len = 30 if h_month % 2 == 1 else 29
        if rem < month_len:
            return h_month, rem + 1
        rem -= month_len
    return 12, rem + 1  # not reached


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        d = ctx.date
        h_month, h_day = hijri_month_day(int(d.year), int(d.month), int(d.day))
        in_window = h_month == SHAWWAL and FIRST_DAY <= h_day <= LAST_DAY
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if in_window and held:
            return None
        if not in_window and not held:
            return None
        return {TICKER: WEIGHT if in_window else 0.0}
