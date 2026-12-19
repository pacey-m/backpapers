"""Turn-of-the-month trading rule on equity index futures.

Paper: Zwergel, B. (2010), "On the exploitability of the turn-of-the-month
effect - an international perspective", Applied Financial Economics.
doi:10.1080/09603101003724307

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, RTY=F, YM=F, each with a 25% weight when active
   (gross exposure 1.0).
2. Rebalance daily. Number the NYSE sessions within each calendar month from 1,
   and also from the end (last session = -1).
3. Turn-of-month window: from the session -2 of a month through session +3 of
   the next month, inclusive (five sessions).
4. To earn the returns of that window with next-close execution, decide on each
   date as follows. On the close of session -3 of the month, set target weights
   to +25% in each future. Keep the weights through the following sessions up
   to and including session +2 of the new month. On the close of session +3 of
   the new month, set all weights to 0.
5. On all other days the target is 0 (flat, cash earns nothing).
6. Expected to be invested about 5 of roughly 21 sessions, so flat about 75% of
   the time.

Implementation notes
* Session -3 is ctx.sessions_left_in_month == 2; session +3 is
  ctx.session_of_month == 3. The holding span (target +25%) covers decisions
  on sessions -3, -2, -1 and +1, +2. Every NYSE month has well over five
  sessions, so the entry and exit days never coincide.
* Inside the span the position is set to +25% each if not already held (in
  normal running that happens only on session -3; it also covers the engine's
  forced first decision if it falls inside the span), and kept unchanged
  (None) otherwise, so drift is not rebalanced away.
* Outside the span the target is 0: if anything is held it is closed,
  otherwise None (nothing to trade).
* Weights are notional futures exposure; positions need no cash.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.25
ENTRY_SESSIONS_LEFT = 2   # session -3 of the month
EXIT_SESSION = 3          # session +3 of the new month


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        in_span = (
            ctx.sessions_left_in_month <= ENTRY_SESSIONS_LEFT
            or ctx.session_of_month < EXIT_SESSION
        )
        held = all(ctx.holdings.get(t, 0.0) != 0.0 for t in self.universe)
        if in_span:
            if held:
                return None
            return {t: WEIGHT for t in self.universe}
        if any(ctx.holdings.get(t, 0.0) != 0.0 for t in self.universe):
            return {t: 0.0 for t in self.universe}
        return None
