"""4-hour Donchian breakout on Bitcoin and Ether.

Paper: Kalwar, M. A. (2026), "Simple Rule-Based Trading Strategies on Bitcoin and
Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and
Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot", Zenodo.
doi:10.5281/zenodo.24689182

Rules (meta.json "rules"):
1. The function is called every hour, on the hour (UTC), from 01:00 to 23:00 and
   at the close (24:00), seven days a week. Orders fill one minute later. It uses
   60-minute bars.
2. Build 4-hour bars from the 60-minute bars, aligned to 00:00, 04:00, 08:00,
   12:00, 16:00 and 20:00 UTC: high is the highest hourly high, low is the lowest
   hourly low, close is the last hourly close. Only completed bars are used.
3. Each coin is handled independently and has a capital slice of 50% of NAV.
   Positions are long or flat, never short.
4. Entry, evaluated only when a 4-hour bar has just completed (decision times
   04:00, 08:00, 12:00, 16:00, 20:00 and 24:00): if the coin is flat and the
   completed bar's close is strictly above the highest high of the 20 completed
   4-hour bars before it, buy.
5. At entry, compute ATR as the simple average of the true range of the last 14
   completed 4-hour bars, including the signal bar. With C the signal bar's
   close, set the stop level to C - 2 x ATR. The stop stays fixed for the life
   of the trade.
6. Position size: the coin's weight is 0.5 x min(1, 0.01 / (2 x ATR / C)) of
   NAV, so that a fall to the stop loses about 1% of the slice, with no
   leverage. The weight is set at entry and not resized while the trade is open.
7. Stop exit, checked at every hourly decision: if the low of any completed
   60-minute bar after the signal time is at or below the stop level, sell the
   whole position.
8. Channel exit, evaluated only when a 4-hour bar has just completed: if the
   completed bar's close is strictly below the lowest low of the 10 completed
   4-hour bars before it, sell the whole position.
9. After any exit, a new entry needs a fresh entry condition at a later 4-hour
   bar completion; there is no re-entry at the same decision time as the exit.
10. If neither coin has an entry or exit at a decision time, return no change.
    Capital not in a position stays in cash. The strategy is expected to be out
    of each coin more than half of the time.

Implementation notes
* The position is read from ctx.holdings. The signal time of an open trade is its
  entry time rounded down to a 4-hour boundary (the fill is one minute after the
  signal), and the stop is recomputed from the 4-hour bars up to that time, so it
  stays fixed without any stored state.
* lookback = 700 hourly bars (about 29 days). If a trade ever lasted so long that
  its signal bar and ATR window had left the data, only the channel exit would
  apply to it.
* A 4-hour bar is built from whichever hourly bars are present; one with none is
  skipped, and no entry or channel exit is evaluated for it.
* The true range is max(high - low, |high - previous close|,
  |low - previous close|). The signal bar is not part of the 20-bar and 10-bar
  channels.
* No entry is made before 20 earlier 4-hour bars exist.
* A coin without an entry or exit is returned as None (left untouched).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_BARS = 20
EXIT_BARS = 10
ATR_BARS = 14
STOP_ATR = 2.0
SLICE = 0.5
RISK_PER_TRADE = 0.01
BAR_HOURS = 4
BAR_FREQ = "4h"
DECISION_TIMES = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]


def four_hour_bars(hourly: pd.DataFrame, now: pd.Timestamp) -> pd.DataFrame:
    """Completed 4-hour bars, indexed by their end time."""
    ends = hourly.index.ceil(BAR_FREQ)
    bars = hourly.groupby(ends).agg({"high": "max", "low": "min", "close": "last"})
    return bars[bars.index <= now]


def average_true_range(bars: pd.DataFrame) -> float:
    """Simple average of the true range of the last ATR_BARS bars."""
    previous = bars["close"].shift(1)
    true_range = pd.concat(
        [
            bars["high"] - bars["low"],
            (bars["high"] - previous).abs(),
            (bars["low"] - previous).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return float(true_range.iloc[-ATR_BARS:].mean())


def entry_weight(bars: pd.DataFrame, now: pd.Timestamp) -> float | None:
    """Weight to buy if the bar ending now breaks out, else None."""
    if len(bars) < ENTRY_BARS + 1 or bars.index[-1] != now:
        return None
    close = float(bars["close"].iloc[-1])
    channel_high = float(bars["high"].iloc[-ENTRY_BARS - 1:-1].max())
    if not close > channel_high:
        return None
    stop_fraction = STOP_ATR * average_true_range(bars) / close
    if stop_fraction <= 0.0:
        return SLICE
    return float(SLICE * min(1.0, RISK_PER_TRADE / stop_fraction))


def stop_hit(hourly: pd.DataFrame, bars: pd.DataFrame, signal_time: pd.Timestamp) -> bool:
    """True if an hourly low since the signal time reached the trade's stop."""
    history = bars[bars.index <= signal_time]
    if len(history) < ATR_BARS + 1:
        return False
    stop = float(history["close"].iloc[-1]) - STOP_ATR * average_true_range(history)
    lows = hourly["low"][hourly.index > signal_time]
    return bool((lows <= stop).any())


def channel_exit(bars: pd.DataFrame, now: pd.Timestamp) -> bool:
    """True if the bar ending now closed below the exit channel."""
    if len(bars) < EXIT_BARS + 1 or bars.index[-1] != now:
        return False
    channel_low = float(bars["low"].iloc[-EXIT_BARS - 1:-1].min())
    return bool(bars["close"].iloc[-1] < channel_low)


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "60Min"
    fields = ["high", "low", "close"]
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        now = ctx.time.ceil("h")
        bar_completed = now.hour % BAR_HOURS == 0
        target: dict[str, float | None] = {ticker: None for ticker in self.universe}

        for ticker in self.universe:
            held = ticker in ctx.holdings
            if not held and not bar_completed:
                continue
            hourly = pd.DataFrame({name: prices[name][ticker] for name in self.fields}).dropna()
            bars = four_hour_bars(hourly, now)

            if held:
                signal_time = ctx.entry_date[ticker].floor(BAR_FREQ)
                if stop_hit(hourly, bars, signal_time) or (bar_completed and channel_exit(bars, now)):
                    target[ticker] = 0.0
            else:
                target[ticker] = entry_weight(bars, now)

        if all(weight is None for weight in target.values()):
            return None
        return target
