"""Post-Diwali (Mahurat) window in Indian equities.

Paper: Kumar, U. (2012), "Is There any Diwali Effect?", Indian Journal of
Finance. https://www.indianjournaloffinance.co.in/index.php/IJF/article/view/72431

Rules (meta.json "rules"):
1. Hard-coded Mahurat (Diwali) dates: 2018-11-07, 2019-10-27, 2020-11-14,
   2021-11-04, 2022-10-24, 2023-11-12, 2024-11-01, 2025-10-21, 2026-11-08.
2. Run on daily decisions. For each Mahurat date M, take the last US session on
   or before M as day 0, with an entry decision on day 0 (the fill occurs at the
   next session's close, which approximates Mahurat day).
3. Target weight in INDA is +1.0 on decision days 0 through 6 (the 7 sessions
   starting at day 0). On day 7 the target is 0 and the position is closed (the
   fill occurs on day 8).
4. On all other days the target weight is 0 (cash, no interest). The strategy is
   in the market only about 7 days per year, so it is out of the market roughly
   97% of the time.
5. No shorting and no leverage.

Implementation notes
* Day 0 must be known on day 0 itself, when the price window ends at the
  decision date and cannot show whether a later session falls on or before M.
  A weekend M is therefore first rolled back to the preceding Friday. Day 0 is
  then the last session in ``prices`` on or before that weekday, provided the
  decision date has reached it. None of the listed dates is affected by an
  NYSE holiday.
* The session count k is the number of rows of ``prices`` between day 0 and the
  decision date. The target is 1.0 for 0 <= k <= 6 and 0 otherwise.
* Entry/exit style: INDA is bought at 1.0 when the target is 1 and it is not
  held. It is kept (``None``, no daily rebalancing of drift) while the target
  stays 1. It is sold when the target turns 0. On all other days the function
  returns ``None``.
* lookback = 30 sessions easily covers the 8-session window.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
MAHURAT_DATES = [
    "2018-11-07", "2019-10-27", "2020-11-14", "2021-11-04", "2022-10-24",
    "2023-11-12", "2024-11-01", "2025-10-21", "2026-11-08",
]
HOLD_SESSIONS = 7  # decision days 0..6
WEIGHT = 1.0


def _day0_weekday(m: pd.Timestamp) -> pd.Timestamp:
    """Latest weekday on or before m (weekend Mahurat dates roll back to Friday)."""
    dow = m.day_of_week
    if dow == 5:
        return m - pd.Timedelta(days=1)
    if dow == 6:
        return m - pd.Timedelta(days=2)
    return m


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 30

    def _in_window(self, prices: pd.DataFrame) -> bool:
        idx = pd.DatetimeIndex(prices.index)
        if idx.tz is not None:
            idx = idx.tz_localize(None)
        idx = idx.normalize()
        t_pos = len(idx) - 1
        t = idx[t_pos]
        for d in MAHURAT_DATES:
            day0 = _day0_weekday(pd.Timestamp(d))
            if t < day0:
                continue
            pos = int(idx.searchsorted(day0, side="right")) - 1
            if pos < 0:
                continue
            k = t_pos - pos
            if 0 <= k < HOLD_SESSIONS:
                return True
        return False

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        target_on = self._in_window(prices)
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if target_on and not held:
            return {TICKER: WEIGHT}
        if not target_on and held:
            return {TICKER: 0.0}
        return None
