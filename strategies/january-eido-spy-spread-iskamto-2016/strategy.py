"""Beginning-of-month effect in Indonesian equities (EIDO).

Paper: Iskamto, D. (2016), "Anomaly Pasar Pada Bursa Efek Indonesia", Jurnal
Tepak Manajemen Bisnis VII(3), 388-398.
https://jtmb.ejournal.unri.ac.id/index.php/JTMB/article/download/3013/2945

Rules (meta.json "rules"):
1. Trade only EIDO, as a stand-in for the Indonesian LQ45 index. The weight is
   either 100% long or 0% (cash); there is no short position, leverage, hedge or
   filter.
2. The beginning of the month is the first 10 trading sessions of each calendar
   month. All later sessions of the month form the other group.
3. Be long over the close-to-close returns of sessions 1 to 10 of each month and
   in cash over all other sessions, following the anomaly's stated direction of
   higher early-month returns (long-or-cash form is our choice). This leaves the
   portfolio out of the market about half of the time.
4. Timing for next-close execution (our choice): on each session t, let k be the
   number of sessions of t's month up to and including t, and r the number of
   sessions left in that month after t. Set the target to 100% if k is 8 or
   less, or r is 1 or less; otherwise set it to 0%. The position is then bought
   at the close of the previous month's last session and sold at the close of
   session 10.

Implementation notes
* k is ctx.session_of_month and r is ctx.sessions_left_in_month. Both come from
  the NYSE schedule, which is published in advance, so there is no look-ahead
  and no need to rebuild the holiday calendar here.
* An explicit target (1.0 or 0.0) is returned on every session, including the
  engine's forced first decision.
* The signal depends only on the calendar, so only a short price window is
  requested.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
LAST_ENTRY_SESSION = 8   # k <= 8: still long after the next close
ENTRY_SESSIONS_LEFT = 1  # r <= 1: buy ahead of the new month


class Strategy(BaseStrategy):
    universe = ["EIDO"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        early_month = ctx.session_of_month <= LAST_ENTRY_SESSION
        month_turn = ctx.sessions_left_in_month <= ENTRY_SESSIONS_LEFT
        return {TICKER: 1.0 if early_month or month_turn else 0.0}
