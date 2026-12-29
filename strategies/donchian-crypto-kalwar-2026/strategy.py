"""4-hour Donchian breakout on Bitcoin and Ether.

Paper: Kalwar, M. A. (2026), "Simple Rule-Based Trading Strategies on Bitcoin and
Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and
Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot", Zenodo.
doi:10.5281/zenodo.24689182

Rules (meta.json "rules"):
1. Trade BTC-USD and ETH-USD independently, long or flat only. Build 4-hour bars
   aligned to UTC (starting at 00:00, 04:00, 08:00, 12:00, 16:00 and 20:00) from
   60-minute bars. Entry and channel-exit signals use completed 4-hour bars and
   are decided at 04:00, 08:00, 12:00, 16:00, 20:00 and the 24:00 close, with the
   order filled one minute later.
2. Channel lengths are fixed per coin, in 4-hour bars: Bitcoin uses an entry
   length N = 100 and an exit length M = 20; Ether uses N = 55 and M = 50. The
   stop multiple is 2 ATR for both.
3. ATR is Wilder's average true range over 14 four-hour bars (our choice),
   computed up to and including the signal bar.
4. Entry, when flat in a coin: buy if the close of the just-completed 4-hour bar
   is strictly above the highest high of the N four-hour bars before it (the
   current bar is excluded).
5. Size at entry: the fraction of the coin's own capital is
   min(1, 0.01 x C / (2 x ATR)), where C is the signal bar's close (our proxy for
   the entry price), so that a fall to the stop loses about 1%. Each coin has
   half of the portfolio (our choice), so the portfolio weight is 0.5 times that
   fraction. The size is not changed while the trade is open.
6. Fixed stop: the stop level is the entry fill price minus 2 x the ATR of the
   signal bar, and it never moves. At every full hour, including the 24:00
   close, sell the whole position if the low of any 60-minute bar completed since
   entry is at or below the stop (hourly checking is our choice).
7. Channel exit, at 4-hour closes only: sell the whole position if the close of
   the just-completed 4-hour bar is strictly below the lowest low of the M
   four-hour bars before it.
8. Hold at most one position per coin, with no adding to it. After an exit, a new
   entry can be made at a later 4-hour close that meets the entry condition.
   Capital not in a position stays in cash. Each coin is expected to be flat well
   over a third of the time (our estimate; the paper does not report time in the
   market).

Implementation notes
* A 4-hour bar is the max high, min low and last close of the 60-minute bars
  available in its block (the open is not needed). Only completed blocks are
  used, and signals need a block that ends at the decision hour. The oldest block
  in the window is dropped because the window may cut it short.
* lookback = 720 hourly bars (30 days, about 180 four-hour bars), limited by the
  start of the intraday data. This covers the longest channel (101 bars).
* The Wilder ATR uses the last 100 true ranges up to its bar, seeded with the
  simple mean of the first 14. The fixed length gives the same value at entry
  and at later stop checks.
* The signal bar of an open trade is the last 4-hour bar ending at or before the
  entry time rounded down to 4 hours, so its ATR is recomputed from prices.
  Data limit: once a trade is about 13 days old, fewer than 100 true ranges
  precede the signal bar in the window, so the recomputed ATR (and the stop) can
  differ slightly from the value at entry. Once fewer than 14 remain (about 27
  days), the stop is no longer checked and only the channel exit applies.
* Only 60-minute bars that start at or after the fill can trigger the stop.
* A held position that is not exited is returned as None (not traded). A coin's
  new weight does not depend on how far the other coin's position has drifted.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CHANNELS = {"BTC-USD": (100, 20), "ETH-USD": (55, 50)}  # (entry N, exit M)
ATR_LENGTH = 14
ATR_HISTORY = 100  # true ranges used for each ATR value
STOP_ATR = 2.0
RISK_PER_TRADE = 0.01
CAPITAL_SHARE = 0.5
BLOCK_HOURS = 4


def wilder_atr(high: np.ndarray, low: np.ndarray, close: np.ndarray, bar: int) -> float:
    """Wilder ATR at position ``bar``; NaN with fewer than ATR_LENGTH true ranges."""
    first = max(0, bar - ATR_HISTORY)
    if bar - first < ATR_LENGTH:
        return float("nan")
    previous = close[first:bar]
    highs = high[first + 1:bar + 1]
    lows = low[first + 1:bar + 1]
    true_range = np.maximum.reduce(
        [highs - lows, np.abs(highs - previous), np.abs(lows - previous)]
    )
    atr = float(true_range[:ATR_LENGTH].mean())
    for value in true_range[ATR_LENGTH:]:
        atr += (float(value) - atr) / ATR_LENGTH
    return atr


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "I"
    lookback = 720
    decision_times = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["high", "low", "close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        decision_hour = ctx.time.ceil("h")
        signal_time = decision_hour.hour % BLOCK_HOURS == 0
        orders: dict[str, float] = {}

        for ticker in self.universe:
            held = ticker in ctx.holdings
            if not held and not signal_time:
                continue

            high = prices["high"][ticker].to_numpy(dtype=float)
            low = prices["low"][ticker].to_numpy(dtype=float)
            close = prices["close"][ticker].to_numpy(dtype=float)
            valid = np.isfinite(high) & np.isfinite(low) & np.isfinite(close)
            index = prices.index[valid]
            high, low, close = high[valid], low[valid], close[valid]

            # 4-hour bars: label each hourly bar by the end of its block and
            # drop the block still in progress.
            labels = index.ceil(f"{BLOCK_HOURS}h")
            complete = np.asarray(labels <= decision_hour)
            labels = labels[complete]
            if len(labels) == 0:
                continue
            changes = np.asarray(labels[1:] != labels[:-1])
            starts = np.flatnonzero(np.concatenate(([True], changes)))
            lasts = np.concatenate((starts[1:], [len(labels)])) - 1
            # The oldest block is dropped: the window may cut it short.
            block_end = labels[starts][1:]
            block_high = np.maximum.reduceat(high[complete], starts)[1:]
            block_low = np.minimum.reduceat(low[complete], starts)[1:]
            block_close = close[complete][lasts][1:]
            if len(block_close) == 0:
                continue

            entry_length, exit_length = CHANNELS[ticker]
            fresh = signal_time and block_end[-1] == decision_hour

            if held:
                entered = ctx.entry_date[ticker]
                # Fixed stop, from the ATR of the signal bar.
                signal_count = int(np.asarray(block_end <= entered.floor(f"{BLOCK_HOURS}h")).sum())
                if signal_count > 0:
                    atr = wilder_atr(block_high, block_low, block_close, signal_count - 1)
                    if np.isfinite(atr):
                        stop = ctx.entry_price[ticker] - STOP_ATR * atr
                        since_entry = np.asarray(index - pd.Timedelta(hours=1) >= entered)
                        if np.any(low[since_entry] <= stop):
                            orders[ticker] = 0.0
                # Channel exit, at 4-hour closes only.
                if fresh and len(block_close) > exit_length:
                    if block_close[-1] < block_low[-(exit_length + 1):-1].min():
                        orders[ticker] = 0.0
            elif fresh and len(block_close) > entry_length:
                if block_close[-1] > block_high[-(entry_length + 1):-1].max():
                    atr = wilder_atr(block_high, block_low, block_close, len(block_close) - 1)
                    if np.isfinite(atr) and atr > 0.0:
                        fraction = min(1.0, RISK_PER_TRADE * block_close[-1] / (STOP_ATR * atr))
                        orders[ticker] = float(CAPITAL_SHARE * fraction)

        if not orders:
            return None
        # A ticker without an order gets None: its position is left as it is.
        return {ticker: orders.get(ticker) for ticker in self.universe}
