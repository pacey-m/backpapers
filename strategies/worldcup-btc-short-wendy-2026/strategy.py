"""Short Bitcoin during the FIFA World Cup.

Paper: Wendy, W., Tandra, H. and Ristyawan, M. R. (2026), "Examining the return
dynamics of Bitcoin and Ethereum around major international football
tournaments", Investment Management and Financial Innovations 23(4).
doi:10.21511/imfi.23(4).2026.16

Rules (meta.json "rules"):
1. Use BTC-USD only. Rebalance daily, on the crypto 24/7 calendar.
2. Tournament windows are hardcoded as inclusive calendar dates: 2018-06-14 to
   2018-07-15, 2022-11-20 to 2022-12-18, and 2026-06-11 to 2026-07-19.
3. On each decision date, set the BTC-USD target weight to -1.0 if the next
   session (the one in which the position will be held) falls inside a window.
   Otherwise set it to 0.
4. In practice the position is entered by a decision on the day before the
   tournament starts, since trades fill at the next close. It is closed by a
   decision on the final day of the tournament.
5. Hold cash outside the windows. The strategy is out of the market roughly 97%
   of the time.

Implementation notes
* On the crypto calendar every UTC day is a session, so the next session is the
  decision date plus one calendar day.
* Rules 3 and 4 together describe an entry/exit rule: the short is opened at -1.0
  (100% of NAV) and closed at the end of the window. While the short is already
  held and the next session is still inside the window, the strategy returns
  None ("no change"), so the position drifts with the price instead of being
  re-sized to exactly -1.0 every day (which would add daily trading costs). This
  is our reading of the rules; outside a window it returns {"BTC-USD": 0.0}.
* No price history is needed; lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
SHORT_WEIGHT = -1.0
WINDOWS = [
    (pd.Timestamp("2018-06-14").date(), pd.Timestamp("2018-07-15").date()),
    (pd.Timestamp("2022-11-20").date(), pd.Timestamp("2022-12-18").date()),
    (pd.Timestamp("2026-06-11").date(), pd.Timestamp("2026-07-19").date()),
]


def _in_window(day) -> bool:
    return any(start <= day <= end for start, end in WINDOWS)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        next_session = (pd.Timestamp(ctx.date) + pd.Timedelta(days=1)).date()
        want_short = _in_window(next_session)
        is_short = ctx.holdings.get(TICKER, 0.0) < 0.0

        if want_short:
            if is_short:
                return None  # keep the open short
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
