"""Turn-of-month effect in cyclical sector ETFs (PSX-inspired).

Paper: Rehman, M. S. u. and Gul, F. (2025), "Decoding temporal anomalies in
interday stock returns: calendar and seasonal patterns in the Pakistan Stock
Exchange", Journal of Islamic Accounting and Business Research.
doi:10.1108/jiabr-02-2025-0108

Rules (meta.json "rules"):
1. Universe: XLB, XLF and XLE, each with a target weight of one third when the
   strategy is invested. The rest of the capital is cash.
2. Calendar: using NYSE sessions, number the sessions of each month from the
   start (1, 2, 3, ...) and from the end (-1 = last session, -2 =
   second-to-last, ...).
3. Decision rule, evaluated daily at the close: if today is the third-to-last
   session of a month (-3), set the target weights to 1/3 each in XLB, XLF and
   XLE (the order fills at the next close, the second-to-last session).
4. If today is the second session of a month (session 2), set all weights to 0
   (this fills at the close of session 3).
5. On every other day return no change.
6. The position therefore captures the returns of the last session of a month
   and the first three sessions of the next month. Expect it to be in cash
   roughly 80% of the time.
7. No shorting and no leverage: the gross exposure is at most 1.

Implementation notes
* Session numbering comes from the engine's NYSE calendar in ``ctx``:
  session -3 is ``ctx.sessions_left_in_month == 2`` and session 2 is
  ``ctx.session_of_month == 2``. The NYSE schedule is published in advance, so
  this is not look-ahead, and it is exact even at the start of the window.
* Every other day returns ``None`` (no change), as rule 5 says. On the engine's
  forced first decision the portfolio starts flat, so "no change" means cash
  unless that date is itself session -3 or session 2 (the simplest reading;
  no extra catch-up entry is added beyond the rules).
* Prices are not needed for the signal; a small lookback is used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["XLB", "XLF", "XLE"]
WEIGHT = 1.0 / 3.0
ENTRY_SESSIONS_LEFT = 2   # session -3: two sessions after it in the month
EXIT_SESSION_OF_MONTH = 2


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.sessions_left_in_month == ENTRY_SESSIONS_LEFT:
            return {t: float(WEIGHT) for t in TICKERS}
        if ctx.session_of_month == EXIT_SESSION_OF_MONTH:
            return {t: 0.0 for t in TICKERS}
        return None
