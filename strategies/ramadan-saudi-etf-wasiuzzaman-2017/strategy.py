"""Ramadan effect in Saudi Arabian equities (KSA ETF).

Paper: Wasiuzzaman, S. and Al-Musehel, N. A. (2017), "Mood, religious
experience and the Ramadan effect", International Journal of Emerging Markets.
doi:10.1108/ijoem-01-2017-0001

Rules (meta.json "rules"):
1. Use a hard-coded table of Ramadan start and end dates (first and last day of
   the month, approximate astronomical dates): 2015-06-18 to 2015-07-16;
   2016-06-06 to 2016-07-05; 2017-05-27 to 2017-06-24; 2018-05-16 to
   2018-06-14; 2019-05-06 to 2019-06-03; 2020-04-24 to 2020-05-23; 2021-04-13
   to 2021-05-12; 2022-04-02 to 2022-05-01; 2023-03-23 to 2023-04-20;
   2024-03-11 to 2024-04-09; 2025-03-01 to 2025-03-30; 2026-02-18 to
   2026-03-19.
2. Each session, if the decision date lies within a Ramadan window (inclusive
   of start and end dates), set the KSA weight to +1.0.
3. Otherwise set the KSA weight to 0 (cash, no interest). Never short.
4. Because trades execute at the next session's close, the position is entered
   one session after the first Ramadan day and exited one session after the
   last. The strategy is expected to be out of the market about 92% of the
   time.

Implementation notes
* The decision date is compared with the windows as a calendar date
  (ctx.date normalised to midnight); both ends are inclusive.
* The rule is treated as entry/exit: when the current position already matches
  the target (held inside a window, flat outside one), the strategy returns
  None so the position is not re-traded back to exactly 100% every session
  while it drifts. It trades only on entry (first session inside a window,
  or a session inside a window when not held) and exit (first session outside
  a window while held).
* The table ends with Ramadan 2026 (as in the rules), so after 2026-03-19 the
  strategy stays in cash until the table is extended.
* Only the decision date matters, so a short lookback suffices.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "KSA"
WEIGHT = 1.0

RAMADAN_WINDOWS = [
    (pd.Timestamp("2015-06-18"), pd.Timestamp("2015-07-16")),
    (pd.Timestamp("2016-06-06"), pd.Timestamp("2016-07-05")),
    (pd.Timestamp("2017-05-27"), pd.Timestamp("2017-06-24")),
    (pd.Timestamp("2018-05-16"), pd.Timestamp("2018-06-14")),
    (pd.Timestamp("2019-05-06"), pd.Timestamp("2019-06-03")),
    (pd.Timestamp("2020-04-24"), pd.Timestamp("2020-05-23")),
    (pd.Timestamp("2021-04-13"), pd.Timestamp("2021-05-12")),
    (pd.Timestamp("2022-04-02"), pd.Timestamp("2022-05-01")),
    (pd.Timestamp("2023-03-23"), pd.Timestamp("2023-04-20")),
    (pd.Timestamp("2024-03-11"), pd.Timestamp("2024-04-09")),
    (pd.Timestamp("2025-03-01"), pd.Timestamp("2025-03-30")),
    (pd.Timestamp("2026-02-18"), pd.Timestamp("2026-03-19")),
]


def in_ramadan(date: pd.Timestamp) -> bool:
    day = pd.Timestamp(date).tz_localize(None) if pd.Timestamp(date).tzinfo else pd.Timestamp(date)
    day = day.normalize()
    return any(start <= day <= end for start, end in RAMADAN_WINDOWS)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if in_ramadan(ctx.date):
            return None if held else {TICKER: WEIGHT}
        return {TICKER: 0.0} if held else None
