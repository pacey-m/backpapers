"""Indonesia Sya'ban-short / Syawal-long Ramadan calendar rule.

Paper: Widyarti, E. T., Wahyudi, S. and Hersugondo, H. (2021), "Map of Changes
in Abnormal Return and Trading Volume Activity: Reviewing the Effect of
Ramadhan in Indonesia", Universal Journal of Accounting and Finance 9(5).
doi:10.13189/ujaf.2021.090519

Rules (meta.json "rules"):
1. Use hardcoded approximate Indonesian Ramadan start dates and Eid al-Fitr
   dates: 2018 start 2018-05-17, Eid 2018-06-15; 2019 start 2019-05-06, Eid
   2019-06-05; 2020 start 2020-04-24, Eid 2020-05-24; 2021 start 2021-04-13,
   Eid 2021-05-13; 2022 start 2022-04-02, Eid 2022-05-02; 2023 start
   2023-03-23, Eid 2023-04-22; 2024 start 2024-03-12, Eid 2024-04-10; 2025
   start 2025-03-01, Eid 2025-03-31; 2026 start 2026-02-18, Eid 2026-03-20.
   Also include the 2017 dates (start 2017-05-27, Eid 2017-06-25) for warm-up.
2. Sya'ban window: sessions from 30 calendar days before the Ramadan start date
   up to the day before the start date.
3. Syawal window: sessions from the Eid date (inclusive) up to 30 calendar days
   after it.
4. Run daily. On a decision date inside a Sya'ban window, the target weight of
   EIDO is -1.0 (short). Inside a Syawal window, +1.0 (long). On all other
   dates, the weight is 0 (cash, no interest).
5. Expected to be out of the market about 80% of the year, since each of the
   two windows lasts about 30 days. Trades execute at the next close, as in the
   standard engine.

Implementation notes
* Windows are evaluated on the decision date ctx.date in calendar days, both
  ends inclusive: Sya'ban = [start - 30 days, start - 1 day], Syawal =
  [Eid, Eid + 30 days] (simplest reading of "up to 30 calendar days after").
* The position is opened at the full target weight (-1.0 or +1.0) on the first
  decision inside a window and then kept (``None``) while the window lasts, so
  it drifts with the price instead of being re-traded to exactly +/-1.0 every
  session. Outside the windows the weight is 0.
* After the last hardcoded year (dates beyond the 2026 Syawal window) the
  weight is 0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
WINDOW_DAYS = 30
WEIGHT = 1.0

# (Ramadan start, Eid al-Fitr), approximate Indonesian dates.
RAMADAN_EID = [
    ("2017-05-27", "2017-06-25"),
    ("2018-05-17", "2018-06-15"),
    ("2019-05-06", "2019-06-05"),
    ("2020-04-24", "2020-05-24"),
    ("2021-04-13", "2021-05-13"),
    ("2022-04-02", "2022-05-02"),
    ("2023-03-23", "2023-04-22"),
    ("2024-03-12", "2024-04-10"),
    ("2025-03-01", "2025-03-31"),
    ("2026-02-18", "2026-03-20"),
]


def _target(date: pd.Timestamp) -> float:
    """Target EIDO weight for a decision date."""
    d = pd.Timestamp(date).normalize()
    window = pd.Timedelta(days=WINDOW_DAYS)
    one_day = pd.Timedelta(days=1)
    for start_s, eid_s in RAMADAN_EID:
        start = pd.Timestamp(start_s)
        eid = pd.Timestamp(eid_s)
        if start - window <= d <= start - one_day:
            return -WEIGHT
        if eid <= d <= eid + window:
            return WEIGHT
    return 0.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        target = _target(ctx.date)
        held = float(ctx.holdings.get(TICKER, 0.0))
        if target == 0.0:
            return {TICKER: 0.0} if held != 0.0 else None
        if held != 0.0 and (held > 0.0) == (target > 0.0):
            return None  # already positioned in this window's direction: keep
        return {TICKER: float(target)}
