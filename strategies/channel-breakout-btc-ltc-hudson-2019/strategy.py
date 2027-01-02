"""Bitcoin and Litecoin 25-day narrow-channel breakout, five-day long or short.

Paper: Hudson, R. S. and Urquhart, A. (2019), "Technical trading and
cryptocurrencies", Annals of Operations Research 297, 191-220.
doi:10.1007/s10479-019-03357-1

Rules (meta.json "rules"):
1. Trade BTC-USD and LTC-USD separately with the same rule, using daily closes.
   Each coin has a sleeve of 50% of NAV (equal split is our choice).
2. Channel: take the 25 daily closes that come before the 2-day breakout window
   (closes t-26 to t-2 on decision day t). Let H be their highest and L their
   lowest. A channel exists only if H is no more than 5% above L
   (H <= 1.05 * L). Measuring the channel before the window is our choice.
3. Channel bounds: the upper bound is 5% above the low (1.05 * L) and the lower
   bound is 5% below the high (0.95 * H).
4. Entry: if a channel exists and both of the last 2 closes (t-1 and t) are at
   least 2.5% above the upper bound (>= 1.025 * 1.05 * L), go long. If both are
   at least 2.5% below the lower bound (<= 0.975 * 0.95 * H), go short. Reading
   0.05 as the channel width and 0.025 as the breakout band, and the 2-day
   confirmation, are our choices.
5. Exit: hold the long or short position for 5 daily sessions, then go flat.
   Breakout signals that occur while a position is open are ignored (our
   choice); a new signal can be taken from the day the position closes.
6. Weights: +0.5 for a coin that is long, -0.5 for a coin that is short, 0
   otherwise, with the remainder in cash. Because a 25-day range of 5% or less
   is rare for these coins, the strategy is expected to be in cash nearly all
   the time.

Implementation notes
* The position is rebuilt on every decision date by walking forward through all
  closes so far (expanding = True), so no state is stored. A signal on day i
  while flat sets the position for decision days i to i+4. On day i+5 it is flat
  unless a new signal fires that day.
* Missing closes are skipped when forming the channel and the confirmation
  window. The 5-day holding period counts daily sessions (rows).
* An order is sent for a coin only when its target direction (long, short or
  flat) differs from the direction held. Otherwise the coin is left untouched.
  So a new signal in the same direction on the day a position expires extends
  the position without a rebalancing trade.
* lookback = 27 is the least needed: 25 channel closes plus 2 confirmation closes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CHANNEL_DAYS = 25
CONFIRM_DAYS = 2
CHANNEL_WIDTH = 0.05
BREAKOUT_BAND = 0.025
HOLD_DAYS = 5
SLEEVE = 0.5


def _position(closes: pd.Series) -> int:
    """Direction (+1 long, -1 short, 0 flat) on the last row of ``closes``."""
    valid = closes.dropna()
    rows = np.flatnonzero(closes.notna().to_numpy())

    before_window = valid.shift(CONFIRM_DAYS)
    high = before_window.rolling(CHANNEL_DAYS).max()
    low = before_window.rolling(CHANNEL_DAYS).min()
    channel = high <= (1.0 + CHANNEL_WIDTH) * low

    long_level = (1.0 + BREAKOUT_BAND) * (1.0 + CHANNEL_WIDTH) * low
    short_level = (1.0 - BREAKOUT_BAND) * (1.0 - CHANNEL_WIDTH) * high
    previous = valid.shift(1)
    go_long = channel & (previous >= long_level) & (valid >= long_level)
    go_short = channel & (previous <= short_level) & (valid <= short_level)
    signal = go_long.to_numpy().astype(int) - go_short.to_numpy().astype(int)

    side = 0
    free_row = 0  # first row on which a new signal can be taken
    for k in np.flatnonzero(signal):
        if rows[k] >= free_row:
            side = int(signal[k])
            free_row = int(rows[k]) + HOLD_DAYS
    return side if len(closes) - 1 < free_row else 0


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "LTC-USD"]
    rebalance = "D"
    lookback = CHANNEL_DAYS + CONFIRM_DAYS
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        orders: dict[str, float | None] = {}
        for coin in self.universe:
            target = _position(prices[coin])
            held = ctx.holdings.get(coin, 0.0)
            current = int(held > 0.0) - int(held < 0.0)
            orders[coin] = None if target == current else SLEEVE * target
        if all(order is None for order in orders.values()):
            return None
        return orders
