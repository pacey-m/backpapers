"""Channel breakout long-short on major cryptocurrencies.

Paper: Hudson, R. S. and Urquhart, A. (2019), "Technical trading and
cryptocurrencies", Annals of Operations Research 297, 191-220.
doi:10.1007/s10479-019-03357-1

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, LTC-USD, XRP-USD. Decide daily at the UTC-day
   close; trades fill at the next close, which the engine handles.
2. Parameters: j = 25 days, channel width c = 50%, breakout threshold x = 1%,
   confirmation d = 2 consecutive days.
3. For each coin on day t, take the previous 25 daily closes (t-25..t-1,
   excluding day t). Let H be their maximum and L their minimum.
4. A channel exists if H <= L*(1+c). Upper bound = L*(1+c). Lower bound = H*(1-c).
5. Long breakout signal on day t: a channel exists and close_t > upper bound*(1+x).
   Short breakout signal on day t: a channel exists and close_t < lower bound*(1-x).
6. A signal is confirmed once it has held on d=2 consecutive days (day t and
   day t-1, each evaluated with its own previous 25 closes). On confirmed long
   set the coin's state to long; on confirmed short set it to short. Otherwise
   keep the previous state.
7. The state is held until the opposite confirmed signal. The initial state is flat.
8. Weights: +0.25 for a long coin, -0.25 for a short coin, 0 when flat. Gross
   exposure is at most 1. The rest is cash earning nothing.
9. Expected to be flat for a substantial share of the time, mainly before the
   first signal, since the channel condition is restrictive.

Implementation notes
* The coin's state is read from ctx.holdings (sign of the held weight; absent =
  flat, which is also the initial state). A coin is traded only when a
  confirmed signal changes its state: it is then set to +0.25 or -0.25.
  Otherwise its position is kept untouched (value None), so between state
  changes the position drifts with the coin's price rather than being reset to
  exactly 0.25 every day. Returning None when no coin changes state.
* A confirmed signal in the direction already held changes nothing (no trade).
* Day t and day t-1 each need their own 25 previous closes, so 27 closes are
  required; lookback = 30. A coin with too few (or missing) closes gives no
  signal and keeps its state.
* Signals use daily closes only.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CHANNEL_DAYS = 25      # j
CHANNEL_WIDTH = 0.50   # c
THRESHOLD = 0.01       # x
CONFIRM_DAYS = 2       # d
SLICE = 0.25


def _signal(closes: np.ndarray, i: int) -> int:
    """+1 long breakout, -1 short breakout, 0 none, for the close at index i."""
    if i < CHANNEL_DAYS:
        return 0
    window = closes[i - CHANNEL_DAYS:i]
    close = closes[i]
    if np.isnan(window).any() or np.isnan(close):
        return 0
    high = float(window.max())
    low = float(window.min())
    if not high <= low * (1.0 + CHANNEL_WIDTH):
        return 0
    upper = low * (1.0 + CHANNEL_WIDTH)
    lower = high * (1.0 - CHANNEL_WIDTH)
    if close > upper * (1.0 + THRESHOLD):
        return 1
    if close < lower * (1.0 - THRESHOLD):
        return -1
    return 0


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD", "XRP-USD"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            closes = prices[t].to_numpy(dtype=float)
            n = len(closes)
            signals = [_signal(closes, n - 1 - k) for k in range(CONFIRM_DAYS)]
            if all(s == 1 for s in signals):
                target = 1
            elif all(s == -1 for s in signals):
                target = -1
            else:
                out[t] = None
                continue
            held = ctx.holdings.get(t, 0.0)
            state = 1 if held > 0 else (-1 if held < 0 else 0)
            if target == state:
                out[t] = None
            else:
                out[t] = float(target * SLICE)
                changed = True
        return out if changed else None
