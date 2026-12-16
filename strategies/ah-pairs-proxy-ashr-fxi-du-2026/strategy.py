"""A-H pairs trading proxy (ASHR vs FXI): z-score of the log price ratio.

Paper: Du, K., Zhou, Z. Z., Kang, S. and Li, J. (2026), "Stock connect and the
decline of cross-market arbitrage: evidence from A-H pairs trading", Applied
Economics Letters. doi:10.1080/13504851.2026.2770799

Rules (meta.json "rules"):
1. Each session, compute the spread s = ln(ASHR close) - ln(FXI close).
2. Formation window: the previous 60 sessions, including the current one.
   Compute the mean and standard deviation of s over that window and
   z = (s - mean) / std.
3. Flat entry: if |z| > 2.0, open a position. If z > 2, short ASHR at -0.5 and
   long FXI at +0.5. If z < -2, long ASHR at +0.5 and short FXI at -0.5.
4. Exit: close both legs (weights 0) when z crosses back through 0, or after 20
   sessions since entry (the trading period), or if |z| exceeds 4 (stop-loss).
5. While a position is open, hold the entry weights unchanged and do not
   re-enter in the opposite direction until flat. After an exit, wait for a new
   entry signal on a later session.
6. Gross exposure is 1.0 when in a position and 0 otherwise, so the strategy is
   out of the market a large part of the time. Decisions use the close and
   trades fill at the next session's close.

Implementation notes
* The current position is read from ctx.holdings: the sign of the ASHR leg
  (or, if only one leg is held, the opposite sign of the FXI leg) gives the
  direction. A short-spread position (ASHR short) was opened on z > 2.
* "z crosses back through 0" is read as: a short-spread position exits once
  z <= 0, a long-spread position once z >= 0.
* "After 20 sessions since entry" exits when ctx.sessions_held >= 20.
* The stop-loss is checked on daily closes only (close-based stop).
* While held and no exit fires, return None (no trade, legs drift).
* On an exit session the strategy returns zero weights and does not enter. Any
  later session with |z| > 2 counts as a new entry signal (simplest reading),
  even in the same direction as the position just closed.
* std is the sample standard deviation (ddof=1) of the 60 spread values. With
  fewer than 60 rows, or a zero/NaN std, no new position is opened; an open
  position is then kept.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 60
ENTRY_Z = 2.0
STOP_Z = 4.0
MAX_SESSIONS = 20
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["ASHR", "FXI"]
    rebalance = "D"
    lookback = WINDOW

    def _zscore(self, prices: pd.DataFrame) -> float:
        if len(prices) < WINDOW:
            return float("nan")
        window = prices[["ASHR", "FXI"]].iloc[-WINDOW:]
        if (window <= 0).any().any() or window.isna().any().any():
            return float("nan")
        spread = np.log(window["ASHR"]) - np.log(window["FXI"])
        std = float(spread.std(ddof=1))
        if not math.isfinite(std) or std <= 0.0:
            return float("nan")
        return (float(spread.iloc[-1]) - float(spread.mean())) / std

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        z = self._zscore(prices)
        ashr = ctx.holdings.get("ASHR", 0.0)
        fxi = ctx.holdings.get("FXI", 0.0)

        if ashr != 0.0 or fxi != 0.0:
            # In a position: +1 = long spread (long ASHR), -1 = short spread.
            direction = 1.0 if (ashr > 0.0 or (ashr == 0.0 and fxi < 0.0)) else -1.0
            held_ticker = "ASHR" if ashr != 0.0 else "FXI"
            if ctx.sessions_held(held_ticker, prices) >= MAX_SESSIONS:
                return {"ASHR": 0.0, "FXI": 0.0}
            if not math.isfinite(z):
                return None
            if abs(z) > STOP_Z:
                return {"ASHR": 0.0, "FXI": 0.0}
            if (direction < 0.0 and z <= 0.0) or (direction > 0.0 and z >= 0.0):
                return {"ASHR": 0.0, "FXI": 0.0}
            return None

        # Flat: look for an entry.
        if not math.isfinite(z):
            return None
        if z > ENTRY_Z:
            return {"ASHR": -LEG, "FXI": LEG}
        if z < -ENTRY_Z:
            return {"ASHR": LEG, "FXI": -LEG}
        return None
