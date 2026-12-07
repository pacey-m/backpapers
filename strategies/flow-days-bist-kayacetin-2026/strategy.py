"""Month-end flow days in Turkish equities.

Paper: Kayacetin, N. V. (2026), "Infrequent Rebalancing and Risk Deferral
Effects in Borsa Istanbul Stock Returns", SSRN. doi:10.2139/ssrn.7683303

Rules (meta.json "rules"):
1. Define the flow window as the last 4 sessions of each calendar month plus the
   first 4 sessions of the following month (8 sessions), counting NYSE sessions.
2. Because a trade decided at the close of session t executes at the close of
   session t+1, the position must be set one session ahead. The target weight in
   TUR is 1.0 when decision session t is one of the last 6 sessions of its month
   (sessions -6 to -1, where -1 is the last session of the month) or one of the
   first 2 sessions of a month (sessions +1 and +2). The target weight is 0 on
   every other decision session.
3. With this timing the position is held from the close of session -5 to the
   close of session +4, so it earns the daily returns of sessions -4, -3, -2,
   -1, +1, +2, +3 and +4.
4. To find a session's position from the end of the month, count the remaining
   weekdays in the current calendar month after date t (numpy busday_count up to
   and including the last calendar day of the month, Monday to Friday). Exclude
   US market holidays where they can be identified; otherwise ignore holidays.
5. When the weight is 0 the capital is held in uninvested cash, which earns
   nothing. There is no leverage and no shorting.
6. Rebalance daily. Return 'no change' unless the target weight differs from the
   current position.

Implementation notes
* Rule 4 asks for the weekdays left in the month after t, with US market
  holidays removed where they can be identified. The engine already provides
  exactly that count from the published NYSE schedule as
  ``ctx.sessions_left_in_month`` (sessions after t in t's month; this is not
  look-ahead), so it is used directly: a Monday-to-Friday busday_count with
  every NYSE holiday removed. Session t is position -k when k-1 sessions remain,
  so positions -6..-1 are ``sessions_left_in_month <= 5``.
* Positions +1 and +2 are ``ctx.session_of_month <= 2``.
* The current position is read from ``ctx.holdings``: any non-zero TUR weight
  counts as "held" (a lone 100% position stays at 1.0 as it drifts). When the
  target matches the current state the strategy returns None (no trade).
* The forced first decision follows the same rule.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "TUR"
LAST_SESSIONS = 6   # decision sessions -6 .. -1
FIRST_SESSIONS = 2  # decision sessions +1 .. +2
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        in_window = (
            ctx.sessions_left_in_month <= LAST_SESSIONS - 1
            or ctx.session_of_month <= FIRST_SESSIONS
        )
        target = WEIGHT if in_window else 0.0
        held = float(ctx.holdings.get(TICKER, 0.0)) != 0.0
        if held == (target != 0.0):
            return None
        return {TICKER: target}
