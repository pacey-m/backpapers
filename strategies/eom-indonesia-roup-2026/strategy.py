"""Turn-of-the-month window in Southeast Asian equity ETFs.

Paper: Roup, A. (2026), "The Turn of the Month Is at the End of the Month in
Jakarta: Calendar Premia in Southeast Asian Equity Markets, Their Anatomy and
Decay, 2000-2026", Zenodo. doi:10.5281/zenodo.24680410

Rules (meta.json "rules"):
1. The turn-of-the-month window is the last trading session of a calendar month
   plus the first three trading sessions of the following month. A day in the
   window means the return from the previous close to that day's close is earned.
   Sessions are NYSE sessions (our choice, because the ETFs trade in the US).
2. Trade three ETFs, one for each of the paper's markets: EIDO (Indonesia), EWM
   (Malaysia) and EWS (Singapore). When in the market, each gets a weight of +1/3
   of NAV (equal weighting across markets is our choice; the paper evaluates each
   market separately).
3. Decide daily. Orders fill at the next session's close, so on decision date t
   look at the session two after t. If that session is in the window, the target
   is long; if not, the target is flat. In practice, buy on the third-to-last
   session of the month (filled at the close of the second-to-last) and sell on
   the second session of the new month (filled at the close of the third).
4. Outside the window hold no position: all capital stays in cash earning nothing.
   There is no trend filter, stop or volatility scaling. The strategy is expected
   to be out of the market about 80% of the time.
5. Each window is one purchase and one sale per ETF. Between entry and exit
   return "no change", so the weights drift and are not rebalanced.

Implementation notes
* Let s be the second NYSE session after t. The position of s in its month
  follows from the NYSE schedule given in ctx, so no holiday list is needed:
  - sessions_left_in_month == 2: s is the last session of t's month;
  - sessions_left_in_month == 1 or 0: s is session 1 or 2 of the next month;
  - session_of_month == 1: s is session 3 of t's month.
  In every other case s is outside the window.
* ctx.holdings tells whether the position is already on. A trade is sent only
  when the target (long or flat) differs from it.
* The first decision enters immediately if s is in the window.
* The signal is purely calendar-based; prices are not used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["EIDO", "EWM", "EWS"]
SLICE = 1.0 / 3.0
EXEC_OFFSET = 2          # s is this many sessions after the decision date
FIRST_SESSIONS = 3       # sessions of the new month that are in the window


class Strategy(BaseStrategy):
    universe = ["EIDO", "EWM", "EWS"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        left = ctx.sessions_left_in_month
        # s is the last session of this month, or an early session of the next one.
        month_turn = left <= EXEC_OFFSET
        # s is still one of the first sessions of the current month.
        early_month = ctx.session_of_month + EXEC_OFFSET <= FIRST_SESSIONS
        in_window = month_turn or early_month
        held = len(ctx.holdings) > 0

        if in_window and not held:
            return {ticker: SLICE for ticker in TICKERS}
        if not in_window and held:
            return {ticker: 0.0 for ticker in TICKERS}
        return None
