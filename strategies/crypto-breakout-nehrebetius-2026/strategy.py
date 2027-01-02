"""Aether Pulse: six-hour channel breakouts in Bitcoin and Ether.

Paper: Dom Inwestycyjny Nehrebetius S.A. (2026), "RiskAnalysisVector: a
trade-filtering layer for rule-based crypto and FX strategies - a 12-month
own-account study", Zenodo. doi:10.5281/zenodo.24573856

Rules (meta.json "rules"):
1. Trade BTC-USD and ETH-USD, each handled independently. Build six-hour candles
   from 60-minute bars, aligned to 00:00-06:00, 06:00-12:00, 12:00-18:00 and
   18:00-24:00 UTC (our choice of alignment). Decide at every full hour (01:00 to
   23:00 and the close). Entries, reversals and size changes happen only when a
   six-hour candle has just completed (06:00, 12:00, 18:00, close); stops are
   also checked at the other hours (our choice).
2. Channel signal: the upper band is the highest high and the lower band the
   lowest low of the 28 completed six-hour candles (7 days) before the latest one
   (construction is our choice). A long breakout is a latest candle closing above
   the upper band; a short breakout is a latest candle closing below the lower
   band.
3. Volume filter: a breakout counts only if the breakout candle's volume is above
   the average volume of the 7 six-hour candles before it (the period unit and
   exclusion of the current candle are our choice).
4. Direction: when flat, a valid long breakout opens a long position and a valid
   short breakout opens a short position. Without a signal the asset stays in
   cash.
5. Position size: risk 1% of current capital per trade with the stop 2 ATR away,
   so the absolute weight at entry is 0.01 x close / (2 x ATR). ATR is the
   14-period average true range of six-hour candles with Wilder smoothing (candle
   length and smoothing are our choice). The weight is fixed at entry.
6. Leverage cap: if the absolute weights of BTC-USD and ETH-USD add up to more
   than 1.5, scale both down proportionally so that they add to 1.5 (applying the
   cap to the combined book is our choice).
7. Trailing stop: for a long, the initial stop is the entry candle's close minus
   2 x ATR(14); at each later six-hour close it becomes the larger of the old stop
   and the highest six-hour close since entry minus 2 x the current ATR. Shorts
   mirror this with the lowest close plus 2 x ATR. If the latest hourly close is
   at or beyond the stop, close the position, and do not re-enter that asset at
   the same decision (close-based ratcheting and checking are our choice).
8. Momentum dying: at a six-hour close, if a valid breakout in the opposite
   direction to the open position occurs, close it and open the opposite position
   sized as a new trade (this definition of the exit is our choice).
9. Volatility doubling: at a six-hour close, if ATR(14) divided by close is at
   least twice its value at entry, halve the position's weight, at most once per
   trade (the reference point at entry is our choice). Otherwise leave positions
   unchanged.

Implementation notes
* Stops are close-based: they are checked on hourly closes only.
* No state is kept between calls. The entry candle is the last six-hour candle
  ending at or before ctx.entry_date. The entry ATR, the trailing stop and
  whether the position was already halved are recomputed from the candles since.
* At a six-hour close the stop is checked as it stood before the new candle. The
  ratcheted stop applies from the next decision.
* Candles are built from whatever hourly bars exist. The oldest candle in the
  window is dropped because it may be partial.
* ATR is seeded with the simple mean of the first 14 true ranges of a trailing
  window of 100 candles. At least 100 completed candles are required.
* The cap is applied when a position is opened, reversed or halved, counting the
  other asset at its current weight. Otherwise the other position is not traded.
* Halving halves the current (drifted) weight.
* lookback = 2400 hours (about 400 candles). A position older than the window
  allows (not expected) takes the oldest candle with an ATR as its entry.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CANDLE = "6h"
CHANNEL = 28
VOLUME_WINDOW = 7
ATR_PERIOD = 14
ATR_WINDOW = 100
RISK = 0.01
STOP_ATRS = 2.0
MAX_GROSS = 1.5
VOL_MULTIPLE = 2.0

# Wilder ATR over a trailing window, written as fixed weights on its true ranges.
_EXPONENTS = np.arange(ATR_WINDOW - 1, -1, -1)
_EXPONENTS[:ATR_PERIOD] = ATR_WINDOW - ATR_PERIOD
ATR_WEIGHTS = (1.0 - 1.0 / ATR_PERIOD) ** _EXPONENTS / ATR_PERIOD


def candles(prices: pd.DataFrame, ends: pd.DatetimeIndex, ticker: str, now: pd.Timestamp):
    """Completed six-hour candles (end, high, low, close, volume) and the latest hourly close."""
    high = prices["high"][ticker].to_numpy(dtype=float)
    low = prices["low"][ticker].to_numpy(dtype=float)
    close = prices["close"][ticker].to_numpy(dtype=float)
    volume = prices["volume"][ticker].to_numpy(dtype=float)
    ok = np.isfinite(high) & np.isfinite(low) & np.isfinite(close)
    high, low, close, volume = high[ok], low[ok], close[ok], np.nan_to_num(volume[ok])
    bar_ends = ends[ok]
    # First bar of every candle except the oldest one, which may be partial.
    starts = np.flatnonzero(bar_ends[1:] != bar_ends[:-1]) + 1
    if len(starts) < ATR_WINDOW:
        return None
    end = bar_ends[starts]
    n = int((end <= now).sum())
    if n < ATR_WINDOW:
        return None
    last_bar = np.append(starts[1:], len(close)) - 1
    return (
        end[:n],
        np.maximum.reduceat(high, starts)[:n],
        np.minimum.reduceat(low, starts)[:n],
        close[last_bar][:n],
        np.add.reduceat(volume, starts)[:n],
        float(close[-1]),
    )


def average_true_range(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> np.ndarray:
    """ATR(14) at every candle (NaN until ATR_WINDOW candles are available)."""
    true_range = high - low
    previous = close[:-1]
    true_range[1:] = np.maximum.reduce(
        [true_range[1:], np.abs(high[1:] - previous), np.abs(low[1:] - previous)]
    )
    atr = np.full(len(close), np.nan)
    atr[ATR_WINDOW - 1:] = np.convolve(true_range, ATR_WEIGHTS[::-1], mode="valid")
    return atr


def breakout(high: np.ndarray, low: np.ndarray, close: np.ndarray, volume: np.ndarray) -> int:
    """+1 / -1 for a valid long / short breakout of the latest candle, else 0."""
    if not volume[-1] > volume[-VOLUME_WINDOW - 1:-1].mean():
        return 0
    if close[-1] > high[-CHANNEL - 1:-1].max():
        return 1
    if close[-1] < low[-CHANNEL - 1:-1].min():
        return -1
    return 0


def entry_size(close: float, atr: float) -> float:
    """Absolute weight of a new trade; 0 if the ATR is zero or missing."""
    if not atr > 0.0:
        return 0.0
    return float(RISK * close / (STOP_ATRS * atr))


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "I"
    decision_times = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["high", "low", "close", "volume"]
    lookback = 2400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        now = ctx.time.ceil(CANDLE) if ctx.is_close else ctx.time
        candle_time = now == now.floor(CANDLE)
        if not candle_time and not ctx.holdings:
            return None

        ends = prices.index.ceil(CANDLE)
        exits: list[str] = []
        sized: dict[str, float] = {}  # new signed weights: entries, reversals, halvings
        for ticker in self.universe:
            held = float(ctx.holdings.get(ticker, 0.0))
            if held == 0.0 and not candle_time:
                continue
            data = candles(prices, ends, ticker, now)
            if data is None:
                continue
            end, high, low, close, volume, latest = data
            n = len(close)
            atr = average_true_range(high, low, close)
            just_closed = candle_time and end[-1] == now

            if held == 0.0:
                if just_closed:
                    signal = breakout(high, low, close, volume)
                    size = entry_size(close[-1], atr[-1])
                    if signal != 0 and size > 0.0:
                        sized[ticker] = signal * size
                continue

            direction = 1 if held > 0.0 else -1
            entry = int((end <= ctx.entry_date[ticker]).sum()) - 1
            entry = max(entry, ATR_WINDOW - 1)

            # Trailing stop, ratcheted up to the previous candle at a six-hour close.
            last = max(entry, n - 2 if just_closed else n - 1)
            signed_close = direction * close[entry:last + 1]
            levels = np.maximum.accumulate(signed_close) - STOP_ATRS * atr[entry:last + 1]
            if direction * latest <= levels.max():
                exits.append(ticker)
                continue
            if not just_closed:
                continue

            if breakout(high, low, close, volume) == -direction:
                sized[ticker] = -direction * entry_size(close[-1], atr[-1])
            elif n - 1 > entry:
                ratio = atr[entry:n] / close[entry:n]
                wide = ratio >= VOL_MULTIPLE * ratio[0]
                if wide[-1] and not wide[1:-1].any():
                    sized[ticker] = 0.5 * held

        if not sized and not exits:
            return None

        if sized:
            book = {
                t: sized.get(t, 0.0 if t in exits else float(ctx.holdings.get(t, 0.0)))
                for t in self.universe
            }
            gross = sum(abs(w) for w in book.values())
            if gross > MAX_GROSS:
                return {t: float(w * MAX_GROSS / gross) for t, w in book.items()}

        target: dict[str, float | None] = {t: None for t in self.universe}
        for ticker in exits:
            target[ticker] = 0.0
        for ticker, weight in sized.items():
            target[ticker] = float(weight)
        return target
