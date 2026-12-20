"""Bear-market regime stock-bond rotation (MSVAR-inspired).

Paper: Kole, E. and van Dijk, D. J. C. (2023), "Moments, shocks and spillovers
in Markov-switching VAR models", Journal of Econometrics.
doi:10.1016/j.jeconom.2023.105474

Rules (meta.json "rules"):
1. Decide daily using SPY closes only. Reconstruct the regime state by running
   through the available history (up to about 700 sessions) in order.
2. Drawdown on each day = SPY close / maximum of SPY closes over the trailing
   252 sessions (including that day) minus 1.
3. The state starts as bull. Switch to bear when drawdown is below -10%. Switch
   back to bull when drawdown is above -5%. Between those two levels the state
   does not change.
4. Bull state: target weights SPY +1.0, IEF 0.
5. Bear state: target weights SPY -0.5, IEF +1.0 (gross exposure 1.5).
6. Execution is at the next session's close, as the engine does. Bear state is
   expected to cover roughly 15-25% of sessions, mostly in 2020 and 2022.

Implementation notes
* lookback = 700 sessions. The trailing 252-session maximum needs 252 closes, so
  the state loop starts on the 252nd row of the window with the state set to
  bull, and runs forward to the decision date. The state on the decision date
  sets the target.
* The window slides by one session per decision, so the reconstructed state is
  always based on the last ~450 drawdown values (as rule 1 describes).
* Rules 4-5 are read as entry/exit targets: the portfolio trades to the target
  weights when the current holdings do not match the state (a state switch, or
  the first decision). Otherwise it returns None and the positions drift with
  prices instead of being rebalanced every session.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HIGH_WINDOW = 252
ENTER_BEAR = -0.10
EXIT_BEAR = -0.05
BULL_WEIGHTS = {"SPY": 1.0, "IEF": 0.0}
BEAR_WEIGHTS = {"SPY": -0.5, "IEF": 1.0}


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        spy = prices["SPY"]
        rolling_high = spy.rolling(HIGH_WINDOW, min_periods=HIGH_WINDOW).max()
        drawdown = (spy / rolling_high - 1.0).to_numpy(dtype=float)

        bear = False
        for dd in drawdown:
            if not np.isfinite(dd):
                continue
            if not bear and dd < ENTER_BEAR:
                bear = True
            elif bear and dd > EXIT_BEAR:
                bear = False

        spy_w = float(ctx.holdings.get("SPY", 0.0))
        ief_w = float(ctx.holdings.get("IEF", 0.0))
        if bear:
            if spy_w < 0.0 and ief_w > 0.0:
                return None
            return dict(BEAR_WEIGHTS)
        if spy_w > 0.0 and ief_w == 0.0:
            return None
        return dict(BULL_WEIGHTS)
