"""Supertrend flip long/short on major crypto pairs.

Paper: Mowrey, A. (2026), "Signals as a Swarm: Walk-Forward Validation of an
Open Chart's Signals with Capability-Weighted Convergence", Zenodo.
doi:10.5281/zenodo.25247764

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, LTC-USD, XRP-USD, BCH-USD. Decide daily at the
   UTC close, using daily closes only.
2. For each coin compute a close-based true range: TR_t = |close_t - close_{t-1}|.
   ATR is the 10-day Wilder-smoothed average of TR (seeded with the simple mean
   of the first 10 TR values).
3. Basic bands: upper = close_t + 3*ATR_t and lower = close_t - 3*ATR_t. Because
   only closes are available, the midpoint is the close itself.
4. Final bands (standard Supertrend recursion):
   final_upper_t = basic_upper_t if basic_upper_t < final_upper_{t-1} or
   close_{t-1} > final_upper_{t-1}, else final_upper_{t-1}.
   final_lower_t = basic_lower_t if basic_lower_t > final_lower_{t-1} or
   close_{t-1} < final_lower_{t-1}, else final_lower_{t-1}.
5. Trend state: flips to long when close_t > final_upper_{t-1}, flips to short
   when close_t < final_lower_{t-1}; otherwise keeps the prior state.
   Initialise from the first valid bar as long if close is above the 10-day
   mean, otherwise short.
6. Target weight per coin is +1/5 if long and -1/5 if short (gross 1.0). The
   position is held until the opposite flip (never flat).
7. Run the recursion over the whole available history (up to about 700 days).
8. Expected to be in the market 100% of the time.

Implementation notes
* lookback = 700 days, as the rules ask. Most coins' Yahoo history starts on
  2017-11-09, so the engine's late-start rule moves the first backtest date to
  when 700 days are available for every coin (around late 2019). That still
  leaves well over the minimum 3 years of backtest.
* The state is recomputed from the full window each day; there is no stored state.
* The first valid bar is index 10 (the first with a seeded ATR, using TR values
  1..10). There the final bands equal the basic bands, and the "10-day mean" is
  the mean of the last 10 closes including that bar.
* Entry/exit handling: a coin already held with the sign of its current state
  gets None (kept, not rebalanced, so it drifts with its price). A coin whose
  state differs from its holding (or is not held) is set to +/-0.2. If no coin
  needs a trade, None is returned.
* A coin with fewer than 11 valid closes gets weight 0 (NaNs are dropped first).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ATR_PERIOD = 10
MULTIPLIER = 3.0
SLICE = 1.0 / 5.0


def supertrend_state(close: np.ndarray) -> int:
    """Return +1 (long) or -1 (short) at the last bar, or 0 if too short."""
    n = len(close)
    if n < ATR_PERIOD + 1:
        return 0
    tr = np.abs(np.diff(close))  # tr[i-1] is TR at bar i
    start = ATR_PERIOD
    atr = float(tr[:ATR_PERIOD].mean())
    upper = close[start] + MULTIPLIER * atr
    lower = close[start] - MULTIPLIER * atr
    state = 1 if close[start] > close[start - ATR_PERIOD + 1:start + 1].mean() else -1
    for t in range(start + 1, n):
        atr = (atr * (ATR_PERIOD - 1) + float(tr[t - 1])) / ATR_PERIOD
        c, c_prev = close[t], close[t - 1]
        if c > upper:
            state = 1
        elif c < lower:
            state = -1
        basic_upper = c + MULTIPLIER * atr
        basic_lower = c - MULTIPLIER * atr
        new_upper = basic_upper if (basic_upper < upper or c_prev > upper) else upper
        new_lower = basic_lower if (basic_lower > lower or c_prev < lower) else lower
        upper, lower = new_upper, new_lower
    return state


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD", "XRP-USD", "BCH-USD"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        trade = False
        for t in self.universe:
            close = prices[t].dropna().to_numpy(dtype=float)
            state = supertrend_state(close)
            target = state * SLICE
            held = ctx.holdings.get(t, 0.0)
            if state != 0 and held != 0.0 and np.sign(held) == state:
                out[t] = None
            else:
                out[t] = float(target)
                if held != 0.0 or target != 0.0:
                    trade = True
        return out if trade else None
