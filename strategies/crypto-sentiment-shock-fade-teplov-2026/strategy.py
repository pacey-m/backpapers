"""Crypto sentiment-shock fade on BTC (price-based fear/greed proxy).

Paper: Teplov, A. S. and Dergileva, A. A. (2026), "Behavioral Spillovers from
Cryptocurrency Markets to High-Risk Equity Segments", Journal of Applied
Economic Research. doi:10.15826/vestnik.2026.25.4.040

Rules (meta.json "rules"):
1. Instrument: BTC-USD only, on the 24/7 crypto calendar, with daily decisions.
2. Sentiment proxy S(t): the 30-day trailing return of BTC close,
   R30(t) = close(t)/close(t-30) - 1, standardised as a z-score against the
   mean and standard deviation of R30 over the previous 365 days (including t).
3. Sentiment change dS(t) = S(t) - S(t-3). Standardise it as a z-score against
   its own mean and standard deviation over the previous 365 days: Z(t).
4. Entry: if Z(t) > 1.0, open a short position with weight -1.0. If Z(t) < -1.0,
   open a long position with weight +1.0. Enter only when flat.
5. Exit: close the position after 5 sessions from entry (weight 0). If a new
   signal in the same direction appears while in a position, do not extend the
   hold. If an opposite signal appears, reverse the position and reset the
   entry date.
6. When flat and there is no signal, the weight is 0 and the rest is cash.
   Never use leverage above 1.

Implementation notes
* Both z-scores use a rolling 365-observation window that includes t, with the
  sample standard deviation (ddof=1). Building Z(t) with full windows needs
  30 + 364 + 3 + 364 + 1 = 762 closes, so lookback = 800 days. Until Z(t) is
  defined (or if its window has zero variance) there is no signal.
* The current position is read from ctx.holdings (only its sign matters, since
  the weight drifts with the price). Holding time is ctx.sessions_held, counted
  from the session the entry filled; the exit order is sent once it reaches 5
  sessions and fills at the next close (engine execution lag).
* An opposite signal is checked before the time exit, so on the exit day an
  opposite signal reverses the position instead of just closing it. A
  same-direction signal on the exit day does not re-enter (enter only when flat).
* On days with no entry, reversal or exit, None is returned (no trade).
* Signals use daily closes only (00:00 UTC Yahoo closes).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
RET_DAYS = 30
Z_WINDOW = 365
CHANGE_DAYS = 3
THRESHOLD = 1.0
HOLD_SESSIONS = 5


def _rolling_z(x: pd.Series, window: int) -> pd.Series:
    mean = x.rolling(window, min_periods=window).mean()
    std = x.rolling(window, min_periods=window).std()
    return (x - mean) / std.where(std > 0.0)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 800

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        close = prices[TICKER]
        r30 = close / close.shift(RET_DAYS) - 1.0
        s = _rolling_z(r30, Z_WINDOW)
        ds = s - s.shift(CHANGE_DAYS)
        z = float(_rolling_z(ds, Z_WINDOW).iloc[-1])

        signal = 0
        if math.isfinite(z):
            if z > THRESHOLD:
                signal = -1
            elif z < -THRESHOLD:
                signal = 1

        held = ctx.holdings.get(TICKER, 0.0)
        position = 0 if held == 0.0 else (1 if held > 0.0 else -1)

        if position == 0:
            if signal != 0:
                return {TICKER: float(signal)}
            return None

        if signal == -position:
            return {TICKER: float(signal)}
        if ctx.sessions_held(TICKER, prices) >= HOLD_SESSIONS:
            return {TICKER: 0.0}
        return None
