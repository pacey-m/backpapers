"""Month-end rebalancing pressure and reversal in Canada and Australia.

Paper: Ratnaike, Y. (2026), "Do Local Rebalancing Signals Predict Equity
Returns? Evidence from Canada and Australia", SSRN working paper.
doi:10.2139/ssrn.7771500

Rules (meta.json "rules"):
1. Universe: two country pairs. Canada uses equity XIU.TO and bond XBB.TO;
   Australia uses equity STW.AX and bond IAF.AX. Use adjusted daily closes on
   the engine's sessions.
2. Month boundaries: the last session of a month is the last engine session of
   that calendar month. Number the sessions of each month from the end
   (last = L0, second-to-last = L1, third-to-last = L2, and so on) and from the
   start (first = F1, second = F2, ...).
3. Month-to-date (MTD) spread for a country on day t: (equity close at t /
   equity close at the previous month's last session - 1) minus (bond close at
   t / bond close at the previous month's last session - 1).
4. Pressure leg: on session L4 (the fifth-to-last session of the month),
   compute each country's MTD spread S. Set s = sign(S); if S is exactly 0 or
   missing, set s = 0. Target weights: equity = -0.5*s and bond = +0.5*s for
   each country. Under next-close execution these weights are in place from
   the close of L3 onward.
5. Reversal leg: on session L1 (the second-to-last session), recompute each
   country's MTD spread S' with the same formula and set s' = sign(S').
   Target weights: equity = +0.5*s' and bond = -0.5*s'.
6. Exit: on session F2 (the second session of the new month), set all weights
   to 0. They fill at the close of F3.
7. On all other sessions, return 'no change', so the strategy is flat between
   F3 and L3. Uninvested capital stays in cash, which earns nothing.

Implementation notes
* L4 / L1 / F2 are read from the engine calendar: ctx.sessions_left_in_month
  == 4 (L4) or == 1 (L1), and ctx.session_of_month == 2 (F2). This uses the
  engine's own session calendar, so no business-day approximation is needed.
* The "previous month's last session" close is the last row of the window
  dated in an earlier calendar month than t. If the window holds no such row,
  the strategy returns "no change".
* A NaN close or NaN spread gives s = 0 for that country (both legs 0).
* The forced first decision is normally neither L4, L1 nor F2, so it returns
  "no change".
* lookback = 40 sessions always contains the previous month's last session on
  any L4 or L1 date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [("XIU.TO", "XBB.TO"), ("STW.AX", "IAF.AX")]  # (equity, bond)
LEG = 0.5
PRESSURE_DAY = 4   # sessions left in month at L4
REVERSAL_DAY = 1   # sessions left in month at L1
EXIT_SESSION = 2   # F2


class Strategy(BaseStrategy):
    universe = ["XIU.TO", "XBB.TO", "STW.AX", "IAF.AX"]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.session_of_month == EXIT_SESSION:
            return {t: 0.0 for t in self.universe}

        if ctx.sessions_left_in_month == PRESSURE_DAY:
            direction = -1.0  # short the MTD winner
        elif ctx.sessions_left_in_month == REVERSAL_DAY:
            direction = 1.0   # long the MTD winner
        else:
            return None

        periods = prices.index.to_period("M")
        prior = prices[periods < periods[-1]]
        if prior.empty:
            return None
        base = prior.iloc[-1]
        close = prices.iloc[-1]

        out: dict[str, float] = {}
        for eq, bd in PAIRS:
            spread = (close[eq] / base[eq] - 1.0) - (close[bd] / base[bd] - 1.0)
            spread = float(spread)
            if not math.isfinite(spread) or spread == 0.0:
                s = 0.0
            else:
                s = 1.0 if spread > 0.0 else -1.0
            out[eq] = float(direction * LEG * s)
            out[bd] = float(-direction * LEG * s)
        return out
