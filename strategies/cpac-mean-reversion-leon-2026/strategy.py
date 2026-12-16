"""Mean reversion in the Peruvian ADR CPAC (5-session z-score contrarian rule).

Paper: León Leyva, R. (2026), "¿Está descontado? Revisión de la eficiencia de
mercado en la BVL utilizando Machine Learning", Revista I+i.
doi:10.71701/m0n38583

Rules (meta.json "rules"):
1. Each session, compute the 5-session log return r5 of CPAC's adjusted close.
2. Compute z = r5 divided by the standard deviation of the overlapping
   5-session log returns over the previous 250 sessions (including today).
3. If flat and z < -1, go long with weight +1.0. If flat and z > 1, go short
   with weight -1.0.
4. Exit to cash when z crosses back through 0 (long: z >= 0; short: z <= 0),
   or after 10 sessions in the position, whichever comes first.
5. With no position and no entry signal, hold 0. While a position is open and
   no exit condition has triggered, return no change.
6. Position size is always 1.0 of NAV, long or short. Uninvested capital earns
   nothing. The strategy is expected to be out of the market most of the time.

Implementation notes
* r5 = ln(P_t / P_{t-5}). The standard deviation is the sample standard
  deviation (ddof=1, the pandas default) of the last 250 overlapping r5 values,
  the current one included. 255 closes are needed; lookback = 260.
* The current position is read from ctx.holdings (its sign: long or short).
* "After 10 sessions in the position" is read as ctx.sessions_held >= 10
  (sessions since the entry session). The exit order then executes at the next
  session's close (EXEC_LAG), like every order.
* Signals are checked on daily closes only, so all exits are close-based.
* If z cannot be computed (NaN or zero volatility), no entry is made and only
  the 10-session time exit can close an open position.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "CPAC"
HORIZON = 5
VOL_WINDOW = 250
ENTRY_Z = 1.0
MAX_HOLD = 10
SIZE = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        logp = np.log(prices[TICKER].astype(float))
        r5 = (logp - logp.shift(HORIZON)).dropna()

        z = float("nan")
        if len(r5) >= VOL_WINDOW:
            sd = float(r5.iloc[-VOL_WINDOW:].std())
            if math.isfinite(sd) and sd > 0.0:
                z = float(r5.iloc[-1]) / sd

        held = float(ctx.holdings.get(TICKER, 0.0))

        if held == 0.0:
            if math.isfinite(z) and z < -ENTRY_Z:
                return {TICKER: SIZE}
            if math.isfinite(z) and z > ENTRY_Z:
                return {TICKER: -SIZE}
            return {TICKER: 0.0}

        if ctx.sessions_held(TICKER, prices) >= MAX_HOLD:
            return {TICKER: 0.0}
        if math.isfinite(z):
            if held > 0.0 and z >= 0.0:
                return {TICKER: 0.0}
            if held < 0.0 and z <= 0.0:
                return {TICKER: 0.0}
        return None
