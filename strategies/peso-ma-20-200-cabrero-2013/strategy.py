"""Mexican peso futures 20/200-day moving-average crossover.

Paper: Hernández Trillo, F., Cermeño, R., Cabrero, R. and Banorte (2013),
"Eficiencia en el Mercado Accionario: Nueva Evidencia para el Caso Mexicano",
Revista Mexicana de Economía y Finanzas 8(1), 53-74. doi:10.21919/remef.v8i1.41

Rules (meta.json "rules"):
1. Trade only the Mexican peso future 6M=F (front contract, back-adjusted daily
   settlement prices, quoted in dollars per peso). Evaluate the signal at the
   close of every session.
2. At each session t, compute the 20-session and the 200-session simple moving
   averages (simple averaging is our choice) of the closes, both including the
   close of t.
3. A buy signal occurs when the 20-session average is above the 200-session
   average at t and was at or below it at t-1. From then on the target weight is
   +1.0 (long the peso future).
4. A sell signal occurs when the 20-session average is below the 200-session
   average at t and was at or above it at t-1. If a buy signal has occurred
   before, the target weight becomes -1.0 (short the peso future).
5. Before the first buy signal in the available history the target weight is 0.
   Sell signals that come before it are ignored. A 20-session average that is
   already above the 200-session average when both are first defined does not
   count as a buy signal.
6. Between signals keep the latest position, with a notional exposure of 100% of
   NAV (size is our choice) and no stops or other filters. After the first buy
   signal the strategy is always long or short.

Implementation notes
* The state is rebuilt from the whole available history on every call
  (expanding = True), so no state is kept between calls. Missing closes are
  dropped before the rolling means are computed.
* A crossing needs both averages at t and t-1, so at least 201 closes.
* "Keep the latest position" is read as not trading between signals: the weight
  is set to +1.0 or -1.0 when the held direction differs from the state, and
  None is returned otherwise. The exposure is therefore 100% of NAV at entry and
  drifts with prices until the next signal.
* On the forced first decision the current state is entered directly.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "6M=F"
FAST = 20
SLOW = 200
SIZE = 1.0


class Strategy(BaseStrategy):
    universe = ["6M=F"]
    rebalance = "D"
    lookback = SLOW + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = self._state(prices[TICKER].dropna()) * SIZE
        held = ctx.holdings.get(TICKER, 0.0)
        if np.sign(held) == np.sign(target):
            return None
        return {TICKER: float(target)}

    def _state(self, closes: pd.Series) -> float:
        """+1 long, -1 short, 0 before the first buy signal."""
        fast = closes.rolling(FAST).mean()
        slow = closes.rolling(SLOW).mean()
        gap = (fast - slow)[slow.notna()].to_numpy()
        if len(gap) < 2:
            return 0.0

        buy = (gap[1:] > 0.0) & (gap[:-1] <= 0.0)
        sell = (gap[1:] < 0.0) & (gap[:-1] >= 0.0)
        if not buy.any():
            return 0.0

        # With at least one buy, the latest crossing is at or after the first buy.
        latest = np.flatnonzero(buy | sell)[-1]
        return 1.0 if buy[latest] else -1.0
