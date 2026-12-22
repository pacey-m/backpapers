"""Nifty turn-of-the-month effect via INDA.

Paper: Deepak, R. S. N. and Viswanath, N. S. M. (2012), "Seasonality and
Sensitivity of NSE Nifty - An Econometric Analysis".
https://eprints.manipal.edu/146460/

Rules (meta.json "rules"):
1. Universe: INDA only. Rebalance daily (D).
2. Define the holding window: from the close of the last NYSE session of each
   calendar month through the close of the 3rd NYSE session of the following
   month. That is the last session of the month plus the first 3 sessions of
   the next month.
3. Because trades fill at the next session's close, the decision to enter is
   taken on the second-to-last session of the month, and the target weight is
   +1.0 INDA on that date. The weight stays +1.0 on every decision date up to
   and including the 2nd session of the new month (which fills at the 3rd
   session's close if the position is rebalanced there).
4. On the 2nd session of the new month, set the target weight to 0. This
   produces an exit at the 3rd session's close. The position therefore earns
   the returns from the last session's close through the 3rd session's close.
5. On all other dates the target weight is 0 (cash, no interest). The strategy
   is expected to be out of the market about 80% of the time.

Implementation notes
* Rules 3 and 4 disagree about the 2nd session of the new month. Rule 4, the
  extraction notes and the stated window (exit at the 3rd session's close with
  a one-session fill lag) all say the target is 0 on that date, so that is what
  is implemented. Target weight +1.0 on these decision dates:
  - the second-to-last session of the month (sessions_left_in_month == 1),
  - the last session of the month (sessions_left_in_month == 0),
  - the 1st session of the new month (session_of_month == 1).
  On every other date (including the 2nd session) the target is 0.
* Sessions are counted with the engine's NYSE calendar fields in ctx.
* Entry/exit style: the strategy buys +1.0 only when the target is +1.0 and
  INDA is not held, sells only when the target is 0 and INDA is held, and
  otherwise returns None so the position drifts without being rebalanced.
* Long only, no stops, no leverage.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        in_window = (
            ctx.sessions_left_in_month <= 1
            or ctx.session_of_month == 1
        )
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if in_window and not held:
            return {TICKER: WEIGHT}
        if not in_window and held:
            return {TICKER: 0.0}
        return None
