"""Extremum-based MACD signal rule on equity ETFs.

Paper: Park, J. J., Moon, J., Lee, H., Yu, H., Jeong, H., Choi, M. and
Hwang, H. (2026), "Transaction Cost Efficiency of Extremum-Based MACD Signal
Rules", Korea Business Review. doi:10.17287/kbr.2026.30.4.297

Rules (meta.json "rules"):
1. For each ETF compute the MACD line = EMA(12) minus EMA(26) of daily adjusted
   closes (standard recursive EMAs with span parameters, computed over the
   available history).
2. Trough signal on day t: MACD[t-1] is the lowest of MACD[t-5..t-1] and
   MACD[t] > MACD[t-1]. Peak signal on day t: MACD[t-1] is the highest of
   MACD[t-5..t-1] and MACD[t] < MACD[t-1].
3. Each ETF has its own state, long or flat. A trough signal sets it long, and
   a peak signal sets it flat. With no signal, keep the previous state (return
   no change). The initial state is flat.
4. Each long ETF gets a weight of 1/6 of NAV (equal slices across the six
   ETFs). Flat slices stay in cash. No shorting.
5. Decide on the daily close; the engine executes at the next session's close.
   Rebalance D.
6. To warm up the state, replay the signal over the available history window
   (about 700 sessions) and take the state on the current date.

Implementation notes
* EMAs use pandas ewm(span=..., adjust=False), started at the first close of
  the window, so they are recomputed from the window on every call.
* The state is replayed over the window: trough -> long, peak -> flat, no
  signal -> previous state, flat before the first signal.
* The replayed state is compared with ctx.holdings. A ticker is traded only
  when the two differ (long state but not held: buy 1/6; flat state but held:
  sell to 0). Otherwise its value is None, so a held slice drifts with its
  price and is not rebalanced back to 1/6. This also syncs the portfolio with
  the warmed-up state at the first decision.
* With fewer than 30 closes the ETF's state is flat.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_SPAN = 12
SLOW_SPAN = 26
EXTREMUM_WINDOW = 5
MIN_CLOSES = 30
SLICE = 1.0 / 6.0


def _replayed_long(close: pd.Series) -> bool:
    """State (True = long) on the last date after replaying the signals."""
    close = close.dropna()
    if len(close) < MIN_CLOSES:
        return False
    ema_fast = close.ewm(span=FAST_SPAN, adjust=False).mean()
    ema_slow = close.ewm(span=SLOW_SPAN, adjust=False).mean()
    macd = ema_fast - ema_slow
    prev = macd.shift(1)
    low = prev.rolling(EXTREMUM_WINDOW).min()
    high = prev.rolling(EXTREMUM_WINDOW).max()
    trough = ((prev == low) & (macd > prev)).to_numpy()
    peak = ((prev == high) & (macd < prev)).to_numpy()
    signal = pd.Series(np.where(trough, 1.0, np.where(peak, 0.0, np.nan)))
    state = signal.ffill().fillna(0.0)
    return bool(state.iloc[-1] > 0.5)


class Strategy(BaseStrategy):
    universe = ["EWY", "SPY", "QQQ", "IWM", "EFA", "EEM"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            long_state = _replayed_long(prices[t])
            held = ctx.holdings.get(t, 0.0) > 0.0
            if long_state and not held:
                out[t] = SLICE
                changed = True
            elif not long_state and held:
                out[t] = 0.0
                changed = True
            else:
                out[t] = None
        return out if changed else None
