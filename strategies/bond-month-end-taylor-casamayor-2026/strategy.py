"""Treasury bond futures month-end trade.

Paper: Taylor-Casamayor (2026), "Do Popular Day-Trading Strategies Work",
Zenodo (CERN European Organization for Nuclear Research).
doi:10.5281/zenodo.25508780

Rules (meta.json "rules"):
1. Trade only the front 30-year Treasury bond future (ZB=F), long or flat,
   never short.
2. In each calendar month, hold the long position over the last 3 trading
   sessions (our choice): enter at the close of the fourth-to-last session and
   exit at the close of the last session of the month. Because orders fill at the
   next session's close, the target is long when the decision date has exactly
   4, 3 or 2 sessions left in its month after it, and flat otherwise.
3. When long, the notional exposure is 100% of NAV (our choice); otherwise the
   weight is 0. The strategy is expected to be out of the market about 85% of
   the time.
4. Count the sessions left in the month from the NYSE calendar known in advance
   (weekdays minus scheduled exchange holidays), never from later price data
   (our choice).

Implementation notes
* The session count is ``ctx.sessions_left_in_month``, which the engine takes
  from the NYSE calendar. No price data is used to count sessions.
* The 100% weight is set on entry. While the target stays long the position is
  held without being resized (``None``), so it drifts with the price until the
  exit. ``None`` is also returned while flat and the target is flat.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ZB=F"
LONG_SESSIONS_LEFT = (2, 3, 4)
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["ZB=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target_long = ctx.sessions_left_in_month in LONG_SESSIONS_LEFT
        held = TICKER in ctx.holdings
        if target_long == held:
            return None
        return {TICKER: LONG_WEIGHT if target_long else 0.0}
