"""Turn-of-month timing on the NIFTY 50 (via INDY).

Paper: Lalwani, A. (2026), "Beat the Drift, Not Zero: A Catalogue of Null Results
for End-of-Day Trading Signals on the National Stock Exchange of India",
Zenodo (tietiy Working Paper 2026-02). doi:10.5281/zenodo.25542745

Rules (meta.json "rules"):
1. Trade one instrument, INDY, as a proxy for the NIFTY 50; the position is long
   only, either 100% of NAV or zero.
2. The turn-of-month window is the returns of four sessions: the last trading
   session of a month and the first three trading sessions of the following month
   (our choice).
3. Because the dates are known in advance, the position is timed on closes: it
   must be bought at the close of the second-to-last session of the month and sold
   at the close of the third session of the next month. With the engine's
   one-session execution delay, set the target to 100% on the decision made at the
   close of the third-to-last session of the month, and to 0% on the decision made
   at the close of the second session of the next month (our choice of exact days).
4. On all other days return no change. Outside the window the portfolio is
   entirely in cash, which is about 80% of sessions. There is no other filter,
   stop or volatility scaling.

Implementation notes
* Session positions come from the engine's published NYSE calendar in ``ctx``, so
  no holiday calendar is rebuilt here and no future prices are needed.
  Third-to-last session: ``sessions_left_in_month == 2``. Second session:
  ``session_of_month == 2``.
* If the engine's forced first decision falls after an entry date, it returns no
  change like any other day, and the strategy waits in cash for the next entry.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDY"
ENTRY_SESSIONS_LEFT = 2  # third-to-last session of the month
EXIT_SESSION_OF_MONTH = 2  # second session of the month
INVESTED = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.sessions_left_in_month == ENTRY_SESSIONS_LEFT:
            return {TICKER: INVESTED}
        if ctx.session_of_month == EXIT_SESSION_OF_MONTH:
            return {TICKER: 0.0}
        return None
