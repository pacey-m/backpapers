"""Indonesian end-of-month premium (last two days), traded with EIDO.

Paper: Roup, A. (2026), "The Turn of the Month Is at the End of the Month in
Jakarta: Calendar Premia in Southeast Asian Equity Markets, Their Anatomy and
Decay, 2000-2026", Zenodo. doi:10.5281/zenodo.24680410

Rules (meta.json "rules"):
1. Trade one instrument, EIDO: either 100% of NAV long or 100% cash. No shorting
   and no leverage.
2. The holding window is the last two trading sessions of every calendar month,
   counted on the NYSE calendar (our choice of calendar). The position must earn
   exactly the returns of those two sessions: from the close of the
   third-to-last session to the close of the last session.
3. Because orders fill at the next session's close, at each daily close let k be
   the number of NYSE sessions left in the current calendar month after that
   date. Target weight is 1.0 when k = 3 or k = 2 (entry fills at the close with
   k = 2), and 0 for every other k (the exit decided at k = 1 fills at the close
   of the month's last session).
4. Apply this every month with no trend, volatility, month-of-year or other
   filter and no stop. This gives one purchase and one sale a month, and the
   portfolio is in cash on roughly 90% of sessions.

Implementation notes
* k is ctx.sessions_left_in_month, which the engine takes from the published
  NYSE schedule (sessions after the decision date in the same month, 0 on the
  last session). No separate holiday calendar is built here.
* The target is returned on every daily call. Prices are not used, so lookback
  is only a few sessions.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
# Values of k (sessions left in the month) at which the target is fully long.
LONG_WHEN_SESSIONS_LEFT = (3, 2)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_window = ctx.sessions_left_in_month in LONG_WHEN_SESSIONS_LEFT
        return {TICKER: 1.0 if in_window else 0.0}
