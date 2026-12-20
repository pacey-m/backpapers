"""Ramadan month effect on Indonesian equities (EIDO).

Paper: Rusmayanti, A., Yusniar, M. W. and Yuniar, A. (2016), "Pengaruh Bulan
Ramadhan terhadap Return Pasar Saham di Bursa Efek Indonesia (1425H-1434H)",
Jurnal Wawasan Manajemen 4(1). doi:10.20527/jwm.v4i1.73

Rules (meta.json "rules"):
1. Use a hard-coded table of Ramadan periods (first fasting day to the day
   before Eid al-Fitr, approximate Gregorian dates): 2016 Jun 6 - Jul 5;
   2017 May 27 - Jun 24; 2018 May 16 - Jun 14; 2019 May 6 - Jun 4;
   2020 Apr 24 - May 23; 2021 Apr 13 - May 12; 2022 Apr 2 - May 1;
   2023 Mar 23 - Apr 20; 2024 Mar 11 - Apr 9; 2025 Mar 1 - Mar 29;
   2026 Feb 18 - Mar 19.
2. Rebalance daily. On each decision date, if the date falls inside a Ramadan
   period, the target weight of EIDO is +1.0.
3. Otherwise the target weight is 0 and the capital stays in cash, which earns
   nothing.
4. Trades execute at the next session's close under the engine's standard
   rules, so the position is entered one session after the first Ramadan day
   is seen and exited one session after the last.
5. The strategy is expected to be out of the market about 90% of the time
   (one month per year).

Implementation notes
* Periods are inclusive at both ends and compared on the decision date's
  calendar day (year, month, day), so time zones play no role.
* Dates outside the table (before 2016 or after the 2026 period) count as
  "not Ramadan": the strategy is in cash there.
* The weight is set to 1.0 when a Ramadan period starts and to 0 when it ends.
  On days whose state matches the current position the strategy returns None
  ("no change"), so the position drifts with EIDO's price instead of being
  re-traded back to exactly 1.0 every session (simplest reading of a
  one-month hold; it avoids daily drift-rebalancing costs).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
WEIGHT = 1.0

# Inclusive (start, end) as (year, month, day) tuples.
RAMADAN_PERIODS: tuple[tuple[tuple[int, int, int], tuple[int, int, int]], ...] = (
    ((2016, 6, 6), (2016, 7, 5)),
    ((2017, 5, 27), (2017, 6, 24)),
    ((2018, 5, 16), (2018, 6, 14)),
    ((2019, 5, 6), (2019, 6, 4)),
    ((2020, 4, 24), (2020, 5, 23)),
    ((2021, 4, 13), (2021, 5, 12)),
    ((2022, 4, 2), (2022, 5, 1)),
    ((2023, 3, 23), (2023, 4, 20)),
    ((2024, 3, 11), (2024, 4, 9)),
    ((2025, 3, 1), (2025, 3, 29)),
    ((2026, 2, 18), (2026, 3, 19)),
)


def in_ramadan(date: pd.Timestamp) -> bool:
    day = (int(date.year), int(date.month), int(date.day))
    return any(start <= day <= end for start, end in RAMADAN_PERIODS)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        want_long = in_ramadan(ctx.date)
        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if want_long == held:
            return None
        return {TICKER: WEIGHT if want_long else 0.0}
