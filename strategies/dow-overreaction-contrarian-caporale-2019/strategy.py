"""Dow overreaction contrarian rule.

Paper: Caporale, G. M. and Plastun, A. (2019), "On stock price overreactions:
frequency, seasonality and information content", Journal of Applied Economics.
doi:10.2139/ssrn.3198485

Rules (meta.json "rules"):
1. Decide each day at the close (D). Compute the daily close-to-close return
   r_t of DIA.
2. Dynamic overreaction threshold: take the mean m and standard deviation s of
   the 250 daily returns before day t (excluding day t). Day t is a downward
   overreaction if r_t < m - 2*s, and an upward overreaction if r_t > m + 2*s.
3. On a downward overreaction day with no open position, target weight +1.0 in
   DIA. On an upward overreaction day with no open position, target weight
   -1.0 in DIA. The order executes at the next session's close, per the engine.
4. Hold the position for 2 sessions after entry, then go to 0 (cash). While a
   position is open, return no change. A new overreaction signal that arrives
   while a position is open is ignored.
5. Otherwise hold 0 (cash, no interest). Expected to be in cash most of the
   time, roughly 90-95% of sessions.

Implementation notes
* The current position is read from ``ctx.holdings``. Its age is
  ``ctx.sessions_held`` (0 on the entry session). The exit is ordered on the
  first decision date where the position has been held 2 sessions. That exit
  order executes at the next session's close, like every order.
* s is the sample standard deviation (ddof=1) of the 250 prior returns.
* At least 251 returns (252 closes) are needed. With fewer, no entry is made.
  lookback = 300 leaves margin.
* On days with no position and no signal, the rule returns None (stay in cash,
  no trade).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "DIA"
WINDOW = 250
K_SIGMA = 2.0
HOLD_SESSIONS = 2
SIZE = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        # Open position: exit after the holding period, otherwise no change.
        if ctx.holdings.get(TICKER, 0.0) != 0.0:
            if ctx.sessions_held(TICKER, prices) >= HOLD_SESSIONS:
                return {TICKER: 0.0}
            return None

        returns = prices[TICKER].pct_change().dropna()
        if len(returns) < WINDOW + 1:
            return None
        r_t = float(returns.iloc[-1])
        past = returns.iloc[-(WINDOW + 1):-1]
        m = float(past.mean())
        s = float(past.std(ddof=1))
        if not (s > 0.0):
            return None

        if r_t < m - K_SIGMA * s:
            return {TICKER: SIZE}
        if r_t > m + K_SIGMA * s:
            return {TICKER: -SIZE}
        return None
