"""Bitcoin RSI 70/20 reversal (long or cash).

Paper: Li, W., Wang, X., Wang, Z. and Yang, M. (2023), "Profitability and
Data-Snooping Tests of Four Technical Trade Strategies for Cryptocurrency Pair
BTC/USDT and ETH/USDT in Cryptocurrency Markets During 2022-2023", Journal of
Accounting and Finance 23(4). doi:10.33423/jaf.v23i4.6453

Rules (meta.json "rules"):
1. Trade BTC-USD only, on the daily crypto calendar (every UTC day). After each
   day's close, evaluate the signal using closes up to and including that day;
   the order trades at the next day's close.
2. Compute the 14-day RSI from the last 15 daily closes. U is the sum of the
   positive one-day price changes among the 14 changes, D is the sum of the
   absolute values of the negative ones, and RSI = 100 * U / (U + D). Use plain
   sums (no Wilder or exponential smoothing). If U + D = 0, there is no signal.
3. The settings are fixed: RSI period 14, upper threshold 70, lower threshold
   20. They are never re-optimised.
4. Buy signal: the previous day's RSI was below 20 and today's RSI is at or
   above 20 (one day below the threshold is enough; our choice). Go long BTC-USD
   with a target weight of 1.0. If already long, keep the position.
5. Sell signal: the previous day's RSI was above 70 and today's RSI is at or
   below 70 (one day above the threshold is enough; our choice). Close the long
   position and hold cash. There is no short selling, so a sell signal while in
   cash does nothing.
6. On all other days make no change. There is no fixed holding period,
   stop-loss, profit target or other filter. The position is either 100% of NAV
   in Bitcoin (our choice of size) or 100% cash, which earns nothing.

Implementation notes
* The intended position is found by replaying the signals over all history up to
  the decision date (expanding = True): long if the most recent signal was a
  buy, cash if it was a sell or if there has been no signal. This keeps no state
  and also covers the engine's forced first decision.
* An order is sent only when the intended position differs from the one held
  (ctx.holdings); otherwise the return value is None, so nothing is rebalanced.
* A buy and a sell cannot occur on the same day; if they did, the sell wins.
* A day with U + D = 0 has no RSI, so no crossing is detected on it or on the
  day after.
* Each RSI is summed over its own 14 changes, so it does not depend on where the
  history starts. lookback = 16 closes gives today's and yesterday's RSI.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
RSI_PERIOD = 14
UPPER = 70.0
LOWER = 20.0
WEIGHT = 1.0


def _rsi(closes: np.ndarray) -> np.ndarray:
    """Plain-sum RSI for every day with RSI_PERIOD changes (NaN if U + D = 0)."""
    windows = np.lib.stride_tricks.sliding_window_view(np.diff(closes), RSI_PERIOD)
    up = np.where(windows > 0.0, windows, 0.0).sum(axis=1)
    down = np.where(windows < 0.0, -windows, 0.0).sum(axis=1)
    total = up + down
    return np.divide(100.0 * up, total, out=np.full(total.shape, np.nan), where=total > 0.0)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = RSI_PERIOD + 2
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna().to_numpy(dtype=float)
        if len(closes) < RSI_PERIOD + 2:
            return None

        rsi = _rsi(closes)
        previous, current = rsi[:-1], rsi[1:]
        buy = (previous < LOWER) & (current >= LOWER)
        sell = (previous > UPPER) & (current <= UPPER)

        signals = np.flatnonzero(buy | sell)
        want_long = signals.size > 0 and not bool(sell[signals[-1]])
        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0

        if want_long == is_long:
            return None
        return {TICKER: WEIGHT if want_long else 0.0}
