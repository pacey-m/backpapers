"""Diwali and Holi holiday window in Indian equities (INDA).

Paper: Sing, N. B., Lalropuii and Singh, R. G. (2025), "Religious practices and
market anomalies: an inquiry into the persistence of the religious holiday
effect", Vilakshan - XIMB Journal of Management. doi:10.1108/xjm-02-2024-0037

Rules (meta.json "rules"):
1. Use a hard-coded list of festival dates. Diwali (Lakshmi Puja): 2018-11-07,
   2019-10-27, 2020-11-14, 2021-11-04, 2022-10-24, 2023-11-12, 2024-11-01,
   2025-10-21, 2026-11-08. Holi (main day): 2018-03-02, 2019-03-21, 2020-03-10,
   2021-03-29, 2022-03-18, 2023-03-08, 2024-03-25, 2025-03-14, 2026-03-04.
2. For each festival date F, define the window as the 3 NYSE sessions before F
   (or before the first session after F if F is not a session) through the 2
   sessions after it.
3. On each daily decision date, the target weight of INDA is +1.0 if the date is
   inside a window (the signal is set at the close of the session before the
   first window day, and execution follows the engine's next-close convention).
   Otherwise the target is 0 (cash, no interest).
4. Never short and never use leverage.

Implementation notes
* F' is F if F is a session, otherwise the first session after F. The window
  is the six sessions F'-3, F'-2, F'-1, F', F'+1, F'+2.
* Reading of rule 3: the target is set one session ahead. On decision date t,
  the target is +1.0 if the next session t+1 lies inside a window. The buy
  order is therefore placed at the close of F'-4 and fills at the close of
  F'-3. The sell order is placed at the close of F'+2 and fills at the close
  of F'+3. In terms of sessions, the target is +1 when
  k = position(F') - position(t) is between -1 and 4.
* When F' is already in the price window, k is counted from the actual session
  index. When F' is in the future, the sessions between t and F' are counted as
  weekdays (numpy business days). No NYSE holiday falls within the 4 sessions
  before any listed festival date, so this count is exact for the listed dates.
* Entry/exit form: the strategy returns None whenever the current position
  already matches the target. The position is then held without being
  rebalanced every day.
* Festival dates past the end of the data are simply never reached.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
FESTIVALS = [
    # Diwali (Lakshmi Puja)
    "2018-11-07", "2019-10-27", "2020-11-14", "2021-11-04", "2022-10-24",
    "2023-11-12", "2024-11-01", "2025-10-21", "2026-11-08",
    # Holi (main day)
    "2018-03-02", "2019-03-21", "2020-03-10", "2021-03-29", "2022-03-18",
    "2023-03-08", "2024-03-25", "2025-03-14", "2026-03-04",
]
SESSIONS_BEFORE = 3
SESSIONS_AFTER = 2
WEIGHT = 1.0


def _in_window_next_session(index: pd.DatetimeIndex) -> bool:
    """True if the session after the last row of ``index`` lies in a festival window."""
    n = len(index)
    t = pd.Timestamp(index[-1]).normalize()
    t_day = np.datetime64(t.date(), "D")
    for f_str in FESTIVALS:
        f = pd.Timestamp(f_str)
        if f <= t:
            # F' (first session on or after F) is already in the window of prices.
            pos = int(index.searchsorted(f, side="left"))
            if pos >= n:
                continue
            k = pos - (n - 1)
        else:
            f_prime = np.busday_offset(np.datetime64(f_str, "D"), 0, roll="forward")
            k = int(np.busday_count(t_day + 1, f_prime + 1))
        # The next session t+1 lies in [F'-3, F'+2], so k = pos(F') - pos(t) is in [-1, 4].
        if -(SESSIONS_AFTER - 1) <= k <= SESSIONS_BEFORE + 1:
            return True
    return False


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        if len(prices.index) == 0:
            return None
        target_long = _in_window_next_session(pd.DatetimeIndex(prices.index))
        held = float(ctx.holdings.get(TICKER, 0.0)) != 0.0
        if target_long and not held:
            return {TICKER: WEIGHT}
        if not target_long and held:
            return {TICKER: 0.0}
        return None
