"""Energy sector shock persistence (XLE minus SPY).

Paper: Benameur, K. B., Ibrahim, Y., Al-Khasawneh, J. A. and Hassanein, A. (2026),
"A Shock to Remember: Dynamic Stock-Market Responses to Armed Conflict",
International Journal of Financial Studies. doi:10.3390/ijfs14110302

Rules (meta.json "rules"):
1. Universe: XLE and SPY, daily adjusted closes, decided every session (D).
2. Spread return: each day compute r_t = XLE daily return minus SPY daily
   return. Shock measure S_t = sum of r over the last 5 sessions (the 5-day
   excess return, including today).
3. Sigma: the standard deviation of non-overlapping-equivalent 5-day excess
   returns, estimated as the standard deviation of daily r over the prior 250
   sessions (excluding the last 5) multiplied by sqrt(5).
4. Entry: if flat and S_t > 2 * sigma, go long XLE (+0.5) and short SPY (-0.5).
   If flat and S_t < -2 * sigma, go short XLE (-0.5) and long SPY (+0.5).
   Gross exposure is 1.0.
5. Hold: keep the position for 20 sessions after entry (entry date counts as
   day 0), returning no change on the days in between; then close both legs
   to zero.
6. No re-entry or reversal while a position is open. After exit, a new signal
   can be taken from the next session on.
7. The trade is market neutral, so it is expected to be invested only a
   minority of the time, since shocks beyond 2 sigma are infrequent.

Implementation notes
* The current position is read from ctx.holdings; the strategy is "flat" when
  neither XLE nor SPY is held.
* The holding period uses ctx.sessions_held, counted from the engine's entry
  date (the session the entry order executed, day 0). When it reaches 20, both
  legs are set to zero; on the days in between the strategy returns None.
* Sigma uses the sample standard deviation (ddof=1) of the 250 daily spread
  returns r ending 5 sessions before today, times sqrt(5).
* With too little history or a non-finite/zero sigma, no entry is taken.
* lookback = 300 sessions (255 daily spread returns need 256 closes).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHOCK_DAYS = 5
SIGMA_WINDOW = 250
THRESHOLD = 2.0
LEG = 0.5
HOLD_SESSIONS = 20


class Strategy(BaseStrategy):
    universe = ["XLE", "SPY"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = [t for t in self.universe if ctx.holdings.get(t, 0.0) != 0.0]
        if held:
            sessions = max(ctx.sessions_held(t, prices) for t in held)
            if sessions >= HOLD_SESSIONS:
                return {"XLE": 0.0, "SPY": 0.0}
            return None

        rets = prices[["XLE", "SPY"]].pct_change()
        spread = (rets["XLE"] - rets["SPY"]).iloc[1:]
        if len(spread) < SIGMA_WINDOW + SHOCK_DAYS:
            return None
        recent = spread.iloc[-SHOCK_DAYS:]
        prior = spread.iloc[-(SIGMA_WINDOW + SHOCK_DAYS):-SHOCK_DAYS]
        if recent.isna().any() or prior.isna().any():
            return None

        shock = float(recent.sum())
        sigma = float(prior.std(ddof=1)) * math.sqrt(SHOCK_DAYS)
        if not (np.isfinite(shock) and np.isfinite(sigma)) or sigma <= 0.0:
            return None

        if shock > THRESHOLD * sigma:
            return {"XLE": LEG, "SPY": -LEG}
        if shock < -THRESHOLD * sigma:
            return {"XLE": -LEG, "SPY": LEG}
        return None
