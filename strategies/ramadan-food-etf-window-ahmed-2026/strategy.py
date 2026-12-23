"""Ramadan window in a food and beverage ETF.

Paper: Ahmed, N. (2026), "Ramadan effect on food stock returns and volatility:
Evidence from the Bangladesh stock market", Research Papers in Economics and
Finance. doi:10.18559/ref.2026.2.4209

Rules (meta.json "rules"):
1. Use the hard-coded Gregorian dates of Ramadan (first to last day of fasting):
   2018 May 16-Jun 14; 2019 May 6-Jun 3; 2020 Apr 24-May 23; 2021 Apr 13-May 12;
   2022 Apr 2-May 1; 2023 Mar 23-Apr 20; 2024 Mar 11-Apr 9; 2025 Mar 1-Mar 30;
   2026 Feb 18-Mar 19.
2. Decide daily. On any session whose date falls inside a Ramadan window, the
   target weight of PBJ is +1.0.
3. On all other sessions the target weight is 0, and the capital stays in cash
   earning nothing.
4. The strategy is expected to be out of the market about 92% of the time.
   There is no leverage and no shorting.

Implementation notes
* Windows are inclusive of both the first and last day of fasting. The decision
  date ctx.date is compared with them; the trade fills at the next session's
  close (engine EXEC_LAG), so entries and exits lag the signal by one session.
* Dates outside the listed years (e.g. 2027 onward) match no window, so the
  target weight there is 0. The rules list no later dates and none are added.
* The full target weight is returned every day. With a single asset at 100% or
  0%, there is no drift to rebalance, so this trades only on entry and exit.
* The signal uses only the calendar, so lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "PBJ"
WEIGHT_IN = 1.0

RAMADAN_WINDOWS = [
    ("2018-05-16", "2018-06-14"),
    ("2019-05-06", "2019-06-03"),
    ("2020-04-24", "2020-05-23"),
    ("2021-04-13", "2021-05-12"),
    ("2022-04-02", "2022-05-01"),
    ("2023-03-23", "2023-04-20"),
    ("2024-03-11", "2024-04-09"),
    ("2025-03-01", "2025-03-30"),
    ("2026-02-18", "2026-03-19"),
]
WINDOWS = [(pd.Timestamp(a), pd.Timestamp(b)) for a, b in RAMADAN_WINDOWS]


def in_ramadan(date: pd.Timestamp) -> bool:
    day = pd.Timestamp(date.date())
    return any(start <= day <= end for start, end in WINDOWS)


class Strategy(BaseStrategy):
    universe = ["PBJ"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {TICKER: WEIGHT_IN if in_ramadan(ctx.date) else 0.0}
