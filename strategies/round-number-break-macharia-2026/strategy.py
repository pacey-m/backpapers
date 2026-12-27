"""Crypto round-number break continuation (hourly).

Paper: Macharia, D. (2026), "The Merchant's Ledger of the Market: What One
Caravan, Two Machines and Four Million Tests Learned About Price, Crowds and
Time", Zenodo (working paper, not peer reviewed). doi:10.5281/zenodo.25613656

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD and LTC-USD, using 60-minute bars (open, high,
   low, close) of the actual, unadjusted dollar price. The strategy decides at
   the end of every UTC hour (01:00, 02:00, ..., 23:00 and the 24:00 close),
   every day including weekends, using only completed bars.
2. For each coin and each completed hourly bar t, the round-level spacing is
   S = 10^(floor(log10(C[t-1])) - 1), where C[t-1] is the previous bar's close.
   Round levels are the multiples of S, that is, prices with two significant
   digits.
3. Up break at bar t: let L = floor(C[t] / S) * S, the highest round level at or
   below the close. There is an up break if the highest high of the 24 bars
   before bar t (t-24 to t-1) is strictly below L.
4. Down break at bar t: let L = ceil(C[t] / S) * S, the lowest round level at or
   above the close. There is a down break if the lowest low of the 24 bars
   before bar t is strictly above L.
5. Position of each coin at a decision: look at the four most recent completed
   bars. If none of them has a break, the coin is flat. Otherwise the position
   follows the most recent of those breaks: long after an up break, short after
   a down break.
6. Weights: each coin has a fixed slot of one third of NAV: +1/3 when long,
   -1/3 when short, 0 when flat. Unused slots stay in cash.
7. Orders are sent only when at least one coin's position (long, short or flat)
   differs from the one currently held; otherwise nothing is changed. No
   stop-loss or profit target is used.

Implementation notes
* Signals are recomputed from the bar history at every decision; entry times are
  not used.
* "Previous 24 bars" means the 24 preceding rows of hourly bars. The open is not
  needed by any rule, so it is not requested.
* A bar has no break if its close, the previous close, or any high or low of
  the 24 earlier bars is missing. A bar that gives both an up and a down break
  is also treated as having no break.
* Levels are compared in units of S, rounded to 9 decimals, to avoid
  floating-point error when a price lies exactly on a level.
* When any coin's position changes, the full target vector is returned, so all
  three slots are reset to their fixed weights.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COINS = ["BTC-USD", "ETH-USD", "LTC-USD"]
BREAK_WINDOW = 24
HOLD_BARS = 4
SLOT = 1.0 / 3.0
DECIMALS = 9
DECISION_TIMES = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]


def latest_break(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> int:
    """Direction (+1 up, -1 down, 0 none) of the latest break in the last HOLD_BARS bars."""
    last = len(close) - 1
    for t in range(last, last - HOLD_BARS, -1):
        if t < BREAK_WINDOW:
            break
        current = float(close[t])
        previous = float(close[t - 1])
        highs = high[t - BREAK_WINDOW:t]
        lows = low[t - BREAK_WINDOW:t]
        if not (math.isfinite(current) and math.isfinite(previous) and previous > 0.0):
            continue
        if not (np.isfinite(highs).all() and np.isfinite(lows).all()):
            continue
        spacing = 10.0 ** (math.floor(math.log10(previous)) - 1)
        units = round(current / spacing, DECIMALS)
        up = round(float(highs.max()) / spacing, DECIMALS) < math.floor(units)
        down = round(float(lows.min()) / spacing, DECIMALS) > math.ceil(units)
        if up != down:
            return 1 if up else -1
    return 0


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "60Min"
    fields = ["high", "low", "close"]
    lookback = 48

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        desired = {
            coin: latest_break(
                prices["high"][coin].to_numpy(dtype=float),
                prices["low"][coin].to_numpy(dtype=float),
                prices["close"][coin].to_numpy(dtype=float),
            )
            for coin in COINS
        }
        held = {coin: int(np.sign(ctx.holdings.get(coin, 0.0))) for coin in COINS}
        if desired == held:
            return None
        return {coin: SLOT * desired[coin] for coin in COINS}
