"""Cointegrated convergence trade on Hong Kong vs China ETFs (EWH / FXI).

Paper: Liu, J. and Timmermann, A. (2013), "Optimal Convergence Trade
Strategies", Review of Financial Studies 26(4), 1048-1086.
doi:10.1093/rfs/hhs130

Rules (meta.json "rules"):
1. Instruments: EWH (Hong Kong) and FXI (China large caps). Decide daily at the
   close; trades execute at the next close.
2. Each day, take the last 500 sessions of closes (or all history if shorter,
   but at least 300). Regress ln(EWH) on ln(FXI) by OLS to get intercept a and
   slope b. Spread s_t = ln(EWH_t) - a - b*ln(FXI_t).
3. Compute z = (s_today - mean(s over the same window)) / std(s over the same
   window).
4. Flat state: if z > 2.0, EWH is expensive: short EWH and long FXI. If
   z < -2.0, EWH is cheap: long EWH and short FXI. Otherwise stay flat.
5. Position sizing: the leg in the cheap asset has weight +w1 and the leg in
   the expensive asset has weight -w2, with ratio w2/w1 equal to |b| for the
   hedge ratio, normalised so that w1 + w2 = 1.0 (gross exposure 100% of NAV).
   When EWH is the long leg, EWH gets +w1 and FXI gets -w2; when EWH is the
   short leg, EWH gets -w2 and FXI gets +w1. The rest is cash.
6. While in a position, keep the entry weights (return no change) and do not
   re-estimate the hedge ratio. Exit to flat when z has crossed back to within
   0.5 of zero (|z| < 0.5, using the current regression), or when |z| > 4.0
   (stop-loss), or after 60 sessions in the trade (time stop).
7. After an exit, wait for a fresh |z| > 2.0 before re-entering. The strategy
   is flat most of the time and market-neutral when invested.

Implementation notes
* The current position is read from ctx.holdings; the entry weights are kept by
  returning None (no trade, positions drift with prices). The hedge ratio is
  fixed at entry because the entry weights are never re-sent.
* "Fresh |z| > 2.0" (rule 7) is read as a crossing: a flat strategy enters only
  when |z| > 2.0 today and |z| <= 2.0 yesterday, so it does not re-enter right
  after a stop-loss or time stop while the spread is still wide. Yesterday's z
  uses the 500 sessions ending yesterday (hence lookback = 501). Consequently,
  if z is already beyond 2.0 at the first decision, the strategy waits for it
  to come back inside and cross again.
* The standard deviation is the sample standard deviation (ddof = 1).
* If b <= 0 no entry is made (extraction note). Fewer than 300 sessions, a
  non-positive price or a zero spread volatility means no signal.
* Signals are checked on daily closes only, so the stop-loss is close-based.
  The time stop fires once the position has been held for 60 sessions
  (ctx.sessions_held >= 60).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
MIN_WINDOW = 300
ENTRY_Z = 2.0
EXIT_Z = 0.5
STOP_Z = 4.0
MAX_HOLD = 60


def _zscore(window: pd.DataFrame) -> tuple[float, float] | None:
    """Return (z of the last spread, OLS slope b) for the window, or None."""
    if len(window) < MIN_WINDOW:
        return None
    ewh = window["EWH"].to_numpy(dtype=float)
    fxi = window["FXI"].to_numpy(dtype=float)
    if not (np.all(np.isfinite(ewh)) and np.all(np.isfinite(fxi))):
        return None
    if np.any(ewh <= 0.0) or np.any(fxi <= 0.0):
        return None
    y = np.log(ewh)
    x = np.log(fxi)
    b, a = np.polyfit(x, y, 1)
    spread = y - a - b * x
    sd = float(np.std(spread, ddof=1))
    if not np.isfinite(sd) or sd <= 0.0:
        return None
    z = (float(spread[-1]) - float(np.mean(spread))) / sd
    if not np.isfinite(z) or not np.isfinite(b):
        return None
    return z, float(b)


class Strategy(BaseStrategy):
    universe = ["EWH", "FXI"]
    rebalance = "D"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today = _zscore(prices.iloc[-WINDOW:])
        if today is None:
            return None
        z, b = today

        in_trade = any(abs(ctx.holdings.get(t, 0.0)) > 0.0 for t in self.universe)
        if in_trade:
            held = max(ctx.sessions_held(t, prices) for t in self.universe
                       if abs(ctx.holdings.get(t, 0.0)) > 0.0)
            if abs(z) < EXIT_Z or abs(z) > STOP_Z or held >= MAX_HOLD:
                return {"EWH": 0.0, "FXI": 0.0}
            return None

        # Flat: enter only on a fresh crossing beyond the entry threshold.
        if abs(z) <= ENTRY_Z or b <= 0.0:
            return None
        yesterday = _zscore(prices.iloc[-WINDOW - 1:-1])
        if yesterday is None or abs(yesterday[0]) > ENTRY_Z:
            return None

        hedge = abs(b)
        w1 = 1.0 / (1.0 + hedge)      # cheap (long) leg
        w2 = hedge / (1.0 + hedge)    # expensive (short) leg
        if z > ENTRY_Z:               # EWH expensive
            return {"EWH": float(-w2), "FXI": float(w1)}
        return {"EWH": float(w1), "FXI": float(-w2)}  # EWH cheap
