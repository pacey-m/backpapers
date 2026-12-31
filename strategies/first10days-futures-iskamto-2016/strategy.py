"""First 10 trading days of the month across futures markets.

Paper: Iskamto, D. (2016), "Anomaly Pasar Pada Bursa Efek Indonesia",
Jurnal Tepak Manajemen Bisnis VII(3), 388-398.

Rules (meta.json "rules"):
1. Universe: nine futures (ES=F, ZN=F, CL=F, GC=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F),
   each with a target weight of +1/9 of NAV when the basket is held, so gross
   exposure is 100% (our choice of markets and weighting).
2. The early-month window is the first 10 trading sessions of each calendar
   month, counted on the NYSE session calendar. All other sessions of the month
   are outside the window.
3. Be long all nine futures for the returns of the window sessions, and hold
   nothing for the returns of all other sessions. There are no short positions.
   The strategy is expected to be out of the market a little over half of the
   time.
4. Timing: an order decided on session d fills at the close of d+1, so the
   decision on d sets the position that earns the return of session d+2. Be long
   if session d+2 is among the first 10 sessions of its month. In practice, with
   d as session k of a month that has N sessions, the target is long if k <= 8 or
   k >= N-1, and flat otherwise. This enters at the close of the last session of
   the previous month and exits at the close of the 10th session (our choice of
   execution).
5. Trade only when the target changes between long and flat. Between those dates
   return 'no change', so weights are not reset to 1/9 inside a window (our
   choice).

Implementation notes
* k is ctx.session_of_month and N - k is ctx.sessions_left_in_month, both taken
  from the published NYSE calendar, so "k >= N-1" is
  "sessions_left_in_month <= 1".
* The current state is read from ctx.holdings: any position means long. On the
  first decision nothing is held, so the basket is bought at once if the target
  is long.
* A future with no price on d when the basket is bought gets weight 0; the others
  stay at 1/9. Under rule 5 it is not added later in the same window.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LAST_EARLY_DECISION = 8       # long while k <= 8
MAX_SESSIONS_LEFT = 1         # long when k >= N-1, i.e. N - k <= 1
SLICE = 1.0 / 9.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "CL=F", "GC=F", "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target_long = (
            ctx.session_of_month <= LAST_EARLY_DECISION
            or ctx.sessions_left_in_month <= MAX_SESSIONS_LEFT
        )
        is_long = any(ctx.holdings.get(t, 0.0) != 0.0 for t in self.universe)

        if target_long == is_long:
            return None
        if not target_long:
            return {t: 0.0 for t in self.universe}

        last = prices.iloc[-1]
        return {t: (SLICE if pd.notna(last[t]) else 0.0) for t in self.universe}
