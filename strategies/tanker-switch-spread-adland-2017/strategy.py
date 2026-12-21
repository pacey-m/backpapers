"""Product vs crude tanker equity spread with entry-exit triggers.

Paper: Adland, R., Hansson, D. and von der Wense, L. (2017), "Valuing cargo
flexibility in oil transportation", Maritime Policy & Management.
doi:10.1080/03088839.2017.1366079

Rules (meta.json "rules"):
1. Each day, compute s = log(STNG) - log(average of the three crude tanker
   prices rebased to 1 at the start of each 250-session window). Equivalently,
   s = log(STNG) - mean(log(DHT), log(FRO), log(NAT)).
2. Compute z = (s - rolling mean of s over the last 250 sessions) / rolling
   standard deviation of s over the last 250 sessions, using data up to the
   decision date.
3. State is flat, long-spread or short-spread. If flat and z > 1.5, go short the
   spread (short STNG, long the crude basket). If flat and z < -1.5, go long the
   spread (long STNG, short the crude basket).
4. Exit to flat when z crosses back through 0.25 in absolute terms: for a short
   spread, when z < 0.25; for a long spread, when z > -0.25. Also exit after 120
   sessions in the position (time stop). Otherwise return no change.
5. Long-spread weights: STNG +0.5, DHT -0.1667, FRO -0.1667, NAT -0.1667.
   Short-spread weights are the exact opposite. Flat means all weights are 0
   (cash earns nothing). Gross exposure is 1.0.
6. Expected to be in a position roughly 40-60% of the time.

Implementation notes
* s uses the second (log-mean) form of rule 1. z on the decision date uses the
  last 250 values of s, the decision date included; the standard deviation is
  the sample one (ddof=1).
* The state is read from ctx.holdings: the sign of the STNG weight (or, if STNG
  is somehow not held, the opposite sign of the crude-basket weights).
* Basket legs are 0.5/3 each so gross exposure is exactly 1.0.
* Time stop: exit when ctx.sessions_held("STNG") >= 120. Signals are checked on
  daily closes only. On a day the position exits the strategy goes flat and
  does not re-enter the same day; re-entry is checked from the next session
  (if z is still beyond the entry band).
* With fewer than 250 sessions of history, or any missing/non-positive price
  or a zero standard deviation, the current state is kept (return None).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
ENTRY_Z = 1.5
EXIT_Z = 0.25
TIME_STOP = 120
LONG_LEG = 0.5
BASKET_LEG = 0.5 / 3.0
PRODUCT = "STNG"
CRUDE = ["DHT", "FRO", "NAT"]


class Strategy(BaseStrategy):
    universe = ["STNG", "DHT", "FRO", "NAT"]
    rebalance = "D"
    lookback = 260

    def _spread_weights(self, side: float) -> dict[str, float]:
        w = {PRODUCT: float(side * LONG_LEG)}
        for t in CRUDE:
            w[t] = float(-side * BASKET_LEG)
        return w

    def _state(self, ctx: Context) -> int:
        stng = ctx.holdings.get(PRODUCT, 0.0)
        if stng > 0:
            return 1
        if stng < 0:
            return -1
        basket = sum(ctx.holdings.get(t, 0.0) for t in CRUDE)
        if basket > 0:
            return -1
        if basket < 0:
            return 1
        return 0

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        window = prices[self.universe].iloc[-WINDOW:]
        if len(window) < WINDOW:
            return None
        values = window.to_numpy(dtype=float)
        if not np.all(np.isfinite(values)) or np.any(values <= 0.0):
            return None

        logs = np.log(values)
        s = logs[:, 0] - logs[:, 1:].mean(axis=1)
        sd = float(np.std(s, ddof=1))
        if not np.isfinite(sd) or sd <= 0.0:
            return None
        z = (float(s[-1]) - float(s.mean())) / sd

        state = self._state(ctx)
        if state == 0:
            if z > ENTRY_Z:
                return self._spread_weights(-1.0)
            if z < -ENTRY_Z:
                return self._spread_weights(1.0)
            return None

        flat = {t: 0.0 for t in self.universe}
        if ctx.sessions_held(PRODUCT, prices) >= TIME_STOP:
            return flat
        if state == -1 and z < EXIT_Z:
            return flat
        if state == 1 and z > -EXIT_Z:
            return flat
        return None
