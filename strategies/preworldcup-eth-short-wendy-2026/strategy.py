"""Pre-World-Cup Ethereum short.

Paper: Wendy, W., Tandra, H. and Ristyawan, M. R. (2026), "Examining the return
dynamics of Bitcoin and Ethereum around major international football
tournaments", Investment Management and Financial Innovations 23(4).
doi:10.21511/imfi.23(4).2026.16

Rules (meta.json "rules"):
1. Use only ETH-USD, with daily sessions on the 24/7 UTC calendar.
2. World Cup start dates (first match): 2018-06-14, 2022-11-20, 2026-06-11.
3. For each start date S, the pre-tournament window is the 30 calendar days
   from S-30 days up to and including S-1 day. That gives 2018-05-15 to
   2018-06-13, 2022-10-21 to 2022-11-19 and 2026-05-12 to 2026-06-10.
4. Each day, if the decision date falls inside a window, set the target weight
   of ETH-USD to -1.0 (short, 100% of NAV). Otherwise set it to 0 (all cash).
5. Trades fill at the next session close as the engine does. The position is
   therefore short for roughly the 30 days of the window, with a one-day shift
   at entry and exit from the fill timing.
6. No leverage beyond 1.0 gross. The strategy is in the market only about 90
   days in total over the whole sample, so it is out roughly 99% of the time.

Implementation notes
* The windows are derived from the hard-coded kickoff dates as inclusive
  ranges [S - 30 days, S - 1 day], compared with the UTC calendar date of the
  decision (ctx.date).
* Rule 4 is read literally: the target is set every day, so inside a window
  the short is reset to exactly -1.0 each day (small daily rebalancing trades
  as the position drifts). Outside a window the target is 0.0; when already
  flat this trades nothing.
* Prices are not used; lookback is kept minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ETH-USD"
KICKOFFS = ["2018-06-14", "2022-11-20", "2026-06-11"]
WINDOW_DAYS = 30
SHORT_WEIGHT = -1.0

WINDOWS = [
    (pd.Timestamp(s) - pd.Timedelta(days=WINDOW_DAYS), pd.Timestamp(s) - pd.Timedelta(days=1))
    for s in KICKOFFS
]


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        day = pd.Timestamp(ctx.date)
        if day.tz is not None:
            day = day.tz_convert("UTC").tz_localize(None)
        day = day.normalize()
        in_window = any(start <= day <= end for start, end in WINDOWS)
        return {TICKER: SHORT_WEIGHT if in_window else 0.0}
