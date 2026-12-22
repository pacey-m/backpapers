"""Hijri waxing-half-month effect on Islamic-country ETFs.

Paper: Weber, C. S. and Nickol, P. (2016), "More on Calendar Effects on
Islamic Stock Markets", Review of Middle East Economics and Finance.
doi:10.1515/rmeef-2015-0039

Rules (meta.json "rules"):
1. Compute the Hijri date (day of month 1-30) of each session date with the
   standard tabular (Kuwaiti) Islamic calendar algorithm, which needs no
   external data.
2. On each session, if the Hijri day of month is 1 to 15, target weights are
   25% in each of EIDO, EWM, TUR and KSA, with no leverage.
3. Otherwise (Hijri day 16 to 30) all weights are 0 and the capital stays in
   cash.
4. Rebalance daily. The weights are fully determined by the calendar day, so
   no signal history is needed. Expected to be invested roughly half the time.

Implementation notes
* The Hijri day is computed from ``ctx.date``, the decision session. Per the
  engine, the target executes at the next session's close; no extra lag is
  added.
* Kuwaiti algorithm: the Julian day number of the Gregorian date (chronological
  JDN, Meeus formula without the -0.5), then the 30-year tabular cycle of 10631
  days from the astronomical epoch JD 1948084 with the 8.01/60 day shift, as in
  the widely used "kuwaiticalendar" routine.
* "Rebalance daily" is read literally: the target weights are returned on every
  session, so in-market days are reset to exactly 25% each (small drift trades).
* Prices are not used; lookback is kept minimal.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["EIDO", "EWM", "TUR", "KSA"]
WEIGHT = 0.25
LAST_IN_MARKET_DAY = 15

HIJRI_YEAR_DAYS = 10631.0 / 30.0
HIJRI_EPOCH_ASTRO = 1948084
CYCLE_DAYS = 10631
SHIFT1 = 8.01 / 60.0


def julian_day_number(year: int, month: int, day: int) -> int:
    """Chronological Julian day number of a Gregorian date."""
    y, m = year, month
    if m < 3:
        y -= 1
        m += 12
    a = math.floor(y / 100)
    b = 2 - a + math.floor(a / 4)
    return int(math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + day + b - 1524)


def hijri_day_of_month(date: pd.Timestamp) -> int:
    """Hijri day of month (1-30) by the Kuwaiti tabular algorithm."""
    jd = julian_day_number(int(date.year), int(date.month), int(date.day))
    z = jd - HIJRI_EPOCH_ASTRO
    cyc = math.floor(z / CYCLE_DAYS)
    z = z - CYCLE_DAYS * cyc
    j = math.floor((z - SHIFT1) / HIJRI_YEAR_DAYS)
    z = z - math.floor(j * HIJRI_YEAR_DAYS + SHIFT1)
    im = math.floor((z + 28.5001) / 29.5)
    if im == 13:
        im = 12
    return int(z - math.floor(29.5001 * im - 29))


class Strategy(BaseStrategy):
    universe = ["EIDO", "EWM", "TUR", "KSA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        day = hijri_day_of_month(ctx.date)
        w = WEIGHT if 1 <= day <= LAST_IN_MARKET_DAY else 0.0
        return {t: float(w) for t in TICKERS}
