"""Buy SPY when the VIX closes above 30 (20-session hold).

Paper: Klimsa, J. (2026), "Buying the Dip versus Holding and Trend Following:
Evidence from the S&P 500, 1999-2026", SSRN working paper.
doi:10.2139/ssrn.7813878

Rules (meta.json "rules"):
1. Each session close, read the ^VIX close and SPY's position state.
2. Entry: if flat and the ^VIX close is above 30, target weight +1.0 in SPY
   (executed at the next session close by the engine). Record the decision
   date as the entry date.
3. Exit: while long, set the target to 0 when either (a) the ^VIX close is
   below 20, or (b) 20 sessions have passed since the entry date (the entry
   date counts as day 0, so exit when sessions since entry >= 20). Otherwise
   keep the position (no change).
4. After an exit, re-entry needs a fresh decision day with VIX above 30. Do not
   re-enter on the same day as an exit decision, and require VIX to be above
   30 on a day after the exit.
5. Cash earns nothing when flat. The weight of ^VIX is always 0. The strategy
   is expected to be invested only about 5-10% of sessions, so it is out of the
   market most of the time.

Implementation notes
* The position state is read from ctx.holdings; no state is kept on self.
* The engine records a position's entry as the session the order executed,
  which is one session after the entry decision (orders execute at the next
  session's close). Sessions since the entry *decision* date are therefore
  ctx.sessions_held("SPY", prices) + EXEC_LAG_SESSIONS (= 1).
* A decision either enters (only when flat) or exits (only when long), so
  re-entry can never happen on an exit decision day. On the session after an
  exit decision the position may still show as long (the exit order fills at
  that close); the exit target 0 is simply repeated, which trades nothing new.
  Re-entry then needs a later decision day, with ^VIX > 30, on which SPY is
  flat.
* If the ^VIX (or SPY) close is missing or not finite, nothing changes (None).
* Days on which neither an entry nor an exit fires return None, so a held
  position drifts untouched and pays no costs.
* ^VIX is a signal only; it always gets weight 0.
* lookback = 60 sessions comfortably covers the 20-session holding period.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_VIX = 30.0
EXIT_VIX = 20.0
MAX_HOLD_SESSIONS = 20
EXEC_LAG_SESSIONS = 1
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "D"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        vix = float(prices["^VIX"].iloc[-1])
        spy = float(prices["SPY"].iloc[-1])
        if not (math.isfinite(vix) and math.isfinite(spy)):
            return None

        is_long = ctx.holdings.get("SPY", 0.0) > 0.0

        if is_long:
            since_entry = ctx.sessions_held("SPY", prices) + EXEC_LAG_SESSIONS
            if vix < EXIT_VIX or since_entry >= MAX_HOLD_SESSIONS:
                return {"SPY": 0.0, "^VIX": 0.0}
            return None

        if vix > ENTRY_VIX:
            return {"SPY": LONG_WEIGHT, "^VIX": 0.0}
        return None
