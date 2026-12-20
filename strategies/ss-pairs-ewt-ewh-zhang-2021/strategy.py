"""State-space filtered spread pairs trading (EWT vs EWH).

Paper: Zhang, G. (2021), "Pairs trading with general state space models",
Quantitative Finance. doi:10.1080/14697688.2021.1890806

Rules (meta.json "rules"):
1. Each day compute spread = ln(EWT close) - ln(EWH close).
2. Filtered spread: exponentially weighted moving average of the spread with
   span 5 (a stand-in for the Kalman/state-space filter).
3. Rolling mean and standard deviation of the filtered spread over the last
   120 sessions; z = (filtered spread - mean) / std.
4. Entry: if flat and z > 2, short EWT (-0.5) and long EWH (+0.5); if flat and
   z < -2, long EWT (+0.5) and short EWH (-0.5). Weights are set on the
   decision date and executed at the next close.
5. Exit to flat when z crosses 0 (the sign of z flips relative to the entry
   side) or when |z| > 4 (stop-loss), or after 60 sessions in the trade.
6. Otherwise hold the existing position (no change). Cash earns nothing.

Implementation notes
* The EWMA uses pandas' default ``ewm(span=5)`` (adjust=True) over the whole
  window. With 250 rows the influence of where the window starts is negligible.
* The rolling standard deviation is the sample one (ddof=1, pandas default).
  The 120 values are the latest 120 filtered spreads, today's included.
* The side of the current position comes from ``ctx.holdings``. A long spread
  is long EWT; a short spread is short EWT. If only EWH is held, its opposite
  sign gives the side.
* Exit conditions: a long spread exits when z >= 0 and a short spread exits
  when z <= 0. Either side exits when |z| > 4. Either side also exits when
  ``ctx.sessions_held`` (sessions since the entry executed) reaches 60. The
  exit order fills at the next close.
* Entry follows rule 4 literally, even if |z| > 4 on the entry day. In that
  case the stop then fires at the next decision.
* All signals are checked on daily closes only, so the stop is close-based.
* If z cannot be computed (NaN or zero std), no entry is made. An open trade
  can then only exit on the time stop.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EWMA_SPAN = 5
Z_WINDOW = 120
ENTRY_Z = 2.0
STOP_Z = 4.0
MAX_SESSIONS = 60
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["EWT", "EWH"]
    rebalance = "D"
    lookback = 250

    def _zscore(self, prices: pd.DataFrame) -> float:
        spread = np.log(prices["EWT"]) - np.log(prices["EWH"])
        filtered = spread.ewm(span=EWMA_SPAN).mean()
        recent = filtered.iloc[-Z_WINDOW:]
        if len(recent) < Z_WINDOW or recent.isna().any():
            return math.nan
        std = float(recent.std())
        if not math.isfinite(std) or std <= 0.0:
            return math.nan
        return (float(recent.iloc[-1]) - float(recent.mean())) / std

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        z = self._zscore(prices)

        ewt = ctx.holdings.get("EWT", 0.0)
        ewh = ctx.holdings.get("EWH", 0.0)
        if ewt > 0.0 or (ewt == 0.0 and ewh < 0.0):
            side = 1    # long spread: long EWT, short EWH
        elif ewt < 0.0 or (ewt == 0.0 and ewh > 0.0):
            side = -1   # short spread: short EWT, long EWH
        else:
            side = 0

        if side == 0:
            if not math.isfinite(z):
                return None
            if z > ENTRY_Z:
                return {"EWT": -LEG, "EWH": LEG}
            if z < -ENTRY_Z:
                return {"EWT": LEG, "EWH": -LEG}
            return None

        held_ticker = "EWT" if ewt != 0.0 else "EWH"
        if ctx.sessions_held(held_ticker, prices) >= MAX_SESSIONS:
            return {"EWT": 0.0, "EWH": 0.0}
        if not math.isfinite(z):
            return None
        if abs(z) > STOP_Z:
            return {"EWT": 0.0, "EWH": 0.0}
        if (side == 1 and z >= 0.0) or (side == -1 and z <= 0.0):
            return {"EWT": 0.0, "EWH": 0.0}
        return None
