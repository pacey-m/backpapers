"""Ashura window long on emerging markets (1-10 Muharram).

Paper: Aqil, M., Ali, M. A. and Memon, I. A. (2026), "Impact of Islamic
Calendar Anomalies on Stock Return: A Comparative Study of Selected Countries
(2000-2026)", Insights (Bhalwal) International Journal of Humanities
Management and Social Sciences. doi:10.68156/qypqaf33

Rules (meta.json "rules"):
1. Compute the Hijri date of each session with the tabular (arithmetic)
   Islamic calendar (30-year cycle, epoch 16 July 622 Julian/civil), using the
   session's calendar date.
2. Define the Ashura window as Hijri month 1 (Muharram), days 1 through 10
   inclusive.
3. Rebalance daily. On each session whose Hijri date falls in the window, the
   target weight is +1.0 in EEM; on all other sessions the target is 0 (cash,
   no interest).
4. The signal is known in advance, since the calendar is deterministic.
   Execution follows the engine convention (fill at the next session's close).
5. The strategy is in the market about 10 calendar days (about 7 sessions) per
   year, and about 97% of the time in cash. No shorting and no leverage.

Implementation notes
* Gregorian date -> Julian Day Number (integer, standard formula) -> tabular
  Hijri date with the civil epoch JDN 1948440 (1 Muharram 1 AH). Leap years
  are those with (11*year + 14) mod 30 < 11; odd months have 30 days, even
  months 29, and month 12 has 30 days in a leap year.
* The decision date is ctx.date (the last row of prices); prices are not used.
* Inside the window the target is 1.0: if EEM is already held, None is returned
  so the position is kept as is (no daily re-balancing of drift, which would only
  add costs); otherwise EEM is bought at 1.0. Outside the window the target is 0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EEM"
HIJRI_EPOCH_JDN = 1948440  # 1 Muharram 1 AH = 16 July 622 (Julian), civil epoch
WINDOW_MONTH = 1           # Muharram
WINDOW_LAST_DAY = 10       # days 1..10 inclusive
WEIGHT = 1.0


def _gregorian_to_jdn(year: int, month: int, day: int) -> int:
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045


def _hijri_month_start(year: int, month: int) -> int:
    """JDN of day 1 of the given tabular Hijri month."""
    return (
        HIJRI_EPOCH_JDN
        + (year - 1) * 354
        + (3 + 11 * year) // 30
        + (59 * (month - 1) + 1) // 2  # ceil(29.5 * (month - 1))
    )


def _jdn_to_hijri(jdn: int) -> tuple[int, int, int]:
    year = (30 * (jdn - HIJRI_EPOCH_JDN) + 10646) // 10631
    while jdn < _hijri_month_start(year, 1):
        year -= 1
    while jdn >= _hijri_month_start(year + 1, 1):
        year += 1
    month = 1
    while month < 12 and jdn >= _hijri_month_start(year, month + 1):
        month += 1
    day = jdn - _hijri_month_start(year, month) + 1
    return year, month, day


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        d = pd.Timestamp(ctx.date)
        _, h_month, h_day = _jdn_to_hijri(_gregorian_to_jdn(d.year, d.month, d.day))
        in_window = h_month == WINDOW_MONTH and 1 <= h_day <= WINDOW_LAST_DAY
        if in_window:
            if ctx.holdings.get(TICKER, 0.0) > 0.0:
                return None
            return {TICKER: WEIGHT}
        return {TICKER: 0.0}
