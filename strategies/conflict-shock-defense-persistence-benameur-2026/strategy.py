"""Defense-sector abnormal shock persistence (armed-conflict proxy).

Paper: Benameur, K. B., Ibrahim, Y., Al-Khasawneh, J. A. and Hassanein, A.
(2026), "A Shock to Remember: Dynamic Stock-Market Responses to Armed
Conflict", International Journal of Financial Studies 14(11), 302.
doi:10.3390/ijfs14110302

Rules (meta.json "rules"):
1. Universe: ITA (traded) and SPY (traded as the hedge). Decisions are made
   daily at the close.
2. Daily excess return e_t = ret(ITA)_t - ret(SPY)_t, using simple daily
   returns of adjusted closes.
3. Shock statistic on day t: S_t = sum of e over the last 5 sessions, divided
   by (std of e over the previous 250 sessions, excluding the last 5, times
   sqrt(5)).
4. If flat and |S_t| > 2.0, open a position at that decision: if S_t > 0,
   weight +0.5 ITA and -0.5 SPY; if S_t < 0, weight -0.5 ITA and +0.5 SPY.
   Fills happen at the next session's close via the engine.
5. Hold the position unchanged (return no change) until 20 sessions after
   entry, then go flat (all weights 0). New shocks are ignored while a
   position is open.
6. Expected to be flat most of the time, because shocks are rare: roughly
   85-95% of days are flat. Cash earns nothing.

Implementation notes
* The shock needs 255 excess returns (5 recent + 250 before them), i.e. 256
  closes; lookback = 300 leaves room. With too little history, a NaN, or a
  zero standard deviation, no position is opened.
* The standard deviation is the sample standard deviation (pandas default,
  ddof=1).
* "Flat" means neither ITA nor SPY appears in ctx.holdings. The holding
  period is counted with ctx.sessions_held from the entry session recorded by
  the engine (the fill session); the position is closed at the first decision
  where it has been held for at least 20 sessions.
* Days with no entry and no exit return None (no trade).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SHOCK_WINDOW = 5
VOL_WINDOW = 250
THRESHOLD = 2.0
HOLD_SESSIONS = 20
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["ITA", "SPY"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = [t for t in self.universe if t in ctx.holdings]
        if held:
            sessions = max(ctx.sessions_held(t, prices) for t in held)
            if sessions >= HOLD_SESSIONS:
                return {"ITA": 0.0, "SPY": 0.0}
            return None

        rets = prices[["ITA", "SPY"]].pct_change()
        excess = (rets["ITA"] - rets["SPY"]).iloc[1:]
        needed = SHOCK_WINDOW + VOL_WINDOW
        if len(excess) < needed:
            return None
        excess = excess.iloc[-needed:]
        if excess.isna().any():
            return None

        recent = float(excess.iloc[-SHOCK_WINDOW:].sum())
        sigma = float(excess.iloc[:-SHOCK_WINDOW].std())
        if not math.isfinite(sigma) or sigma <= 0.0:
            return None
        shock = recent / (sigma * math.sqrt(SHOCK_WINDOW))
        if not math.isfinite(shock) or abs(shock) <= THRESHOLD:
            return None
        if shock > 0:
            return {"ITA": LEG, "SPY": -LEG}
        return {"ITA": -LEG, "SPY": LEG}
