"""Month-end Treasury rally: last three trading days (IEF).

Paper: Wu, A. (2026), "Can Flow Beat the Date? Date, Dose and the Month-End
Treasury Rally". doi:10.5281/zenodo.25699637

Rules (meta.json "rules"):
1. Trade only IEF. The target is either 100% of NAV in IEF or 0%, with no
   leverage and no short position; capital not in IEF is held as cash.
2. For each calendar month, let T be its last trading session and T-1, T-2, T-3
   the sessions before it. Sessions are NYSE sessions (our choice), counted from
   the holiday calendar that is known in advance.
3. Entry: buy IEF at the close of T-3, the fourth-to-last session of the month.
   Because orders fill at the next session's close, the target of 100% is set on
   the decision date T-4, when exactly 4 scheduled sessions remain in the month,
   and stays at 100% on T-3 and T-2.
4. Exit: sell at the close of T, so the target is set to 0% on the decision date
   T-1 and stays at 0% until the next month's T-4. The same applies in every
   month, with no other signal, filter or stop. The position earns the returns of
   the last three sessions and is out of the market about 86% of the time.

Implementation notes
* The number of scheduled NYSE sessions after the decision date in its month is
  ctx.sessions_left_in_month (0 = T), which the engine takes from the calendar
  known in advance. It is never inferred from price rows.
* The target is 100% when 2 to 4 sessions remain (T-4, T-3, T-2) and 0%
  otherwise.
* None is returned when the position already matches the target, so a held
  position is not re-traded every day.
* A first decision that falls inside the window takes the window's target.
* No price history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "IEF"
FIRST_SESSIONS_LEFT = 4  # decision date T-4: fills at the close of T-3
LAST_SESSIONS_LEFT = 2   # decision date T-2: last day the 100% target is set


class Strategy(BaseStrategy):
    universe = ["IEF"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        in_window = LAST_SESSIONS_LEFT <= ctx.sessions_left_in_month <= FIRST_SESSIONS_LEFT
        held = TICKER in ctx.holdings
        if in_window == held:
            return None
        return {TICKER: 1.0 if in_window else 0.0}
