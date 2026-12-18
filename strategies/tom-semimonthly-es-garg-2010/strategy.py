"""Turn-of-the-month effect on S&P 500 futures.

Paper: Garg, A. K., Bodla, B. S. and Chhabra, S. (2010), "Seasonal Anomalies
in Stock Returns: A Study of Developed and Emerging Markets", IIMS Journal of
Management Science. doi:10.1177/ims.2010.1.2.165

Rules (meta.json "rules"):
1. Use ES=F daily returns on NYSE sessions. Rebalance daily ('D').
2. Define the turn-of-month window as the last session of a calendar month
   plus the first 3 sessions of the next month (4 sessions in total).
3. Because trades fill at the next session's close, enter the long by deciding
   on the second-to-last session of the month (target weight +1.0). The fill at
   the last session's close captures the last session's close onward.
4. On every later day inside the window keep weight +1.0. Decide to exit on the
   2nd session of the new month, so the position is closed at the close of the
   3rd session of that month (weight 0).
5. Outside the window the weight is 0 and cash earns nothing.
6. Identify the second-to-last session of a month from the NYSE session
   calendar in the available history. If the future calendar is unknown, use
   the known session dates of the month to find it.

Implementation notes
* The NYSE calendar is published in advance, so ctx.sessions_left_in_month
  identifies the second-to-last (1 left) and last (0 left) sessions of the
  month without look-ahead; ctx.session_of_month gives the 1st/2nd sessions.
* Target is +1.0 on decision dates that are the second-to-last or last session
  of a month or the 1st session of a month; 0 on every other decision date
  (so the decision on the 2nd session of the month gives 0).
* Entry/exit style: the current position is read from ctx.holdings. When it
  already matches the target (long vs flat), return None so the position is
  not rebalanced daily (it drifts with the price). Otherwise the target is
  sent. This also handles the forced first decision, wherever it falls.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        in_window = ctx.sessions_left_in_month <= 1 or ctx.session_of_month == 1
        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if in_window == held:
            return None
        return {TICKER: LONG_WEIGHT if in_window else 0.0}
