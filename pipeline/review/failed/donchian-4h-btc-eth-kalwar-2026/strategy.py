"""4-Hour Donchian Channel Breakout on Bitcoin and Ether.

Paper: Kalwar, M. A. (2026), "Simple Rule-Based Trading Strategies on Bitcoin
and Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and
Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot", Zenodo.
doi:10.5281/zenodo.24689182

Rules (meta.json "rules"):
1. Capital is split into two fixed sleeves of 50% each, one for BTC-USD and one
   for ETH-USD. Each sleeve is managed independently and is either flat
   (weight 0) or long; there are no short positions.
2. Build 4-hour bars from 60-minute bars aligned to UTC midnight: 00:00-04:00,
   04:00-08:00, 08:00-12:00, 12:00-16:00, 16:00-20:00 and 20:00-24:00. Each
   4-hour bar's high is the max of its four hourly highs, its low the min of
   their lows, and its close the last hourly close.
3. Decisions are taken at the end of each 4-hour bar, at UTC times 04:00,
   08:00, 12:00, 16:00, 20:00 and 'close' (24:00). Each decision uses only
   completed 4-hour bars, and orders fill one minute later.
4. ATR is the simple average of the true range over the last 14 completed
   4-hour bars. True range is the max of (high - low), |high - previous close|
   and |low - previous close|.
5. Entry: if a sleeve is flat and the just-completed bar's close is strictly
   above the highest high of the 20 completed 4-hour bars before it (excluding
   the just-completed bar), go long that coin.
6. Sizing at entry: stop distance = 2 x ATR. Sleeve fraction =
   min(1, 0.01 / (2 x ATR / close)). The coin's portfolio weight =
   0.5 x sleeve fraction; the rest of the sleeve stays in cash. Record the stop
   price = entry close - 2 x ATR. The position is not resized while open.
7. Exit: if a sleeve is long and the just-completed bar's close is strictly
   below the lowest low of the 10 completed 4-hour bars before it, set the
   coin's weight to 0.
8. Stop: if a sleeve is long and the just-completed bar's close is at or below
   the recorded stop price, set the coin's weight to 0. The stop is checked
   only at the 4-hour decision times, using the bar close.
9. At decision times with no entry, exit or stop, return 'no change'. An exit
   and a new entry cannot happen at the same decision.

Implementation notes
* Hourly bars are indexed by their END time; each is assigned to the 4-hour
  bucket floor(end - 1 minute, 4h), so the bar ending at 24:00 (next day 00:00)
  belongs to the 20:00-24:00 bucket. The first bucket of the window is dropped
  if it is truncated (fewer than four hourly bars); the last bucket is dropped
  if it is still in progress (its last hourly bar ends before the bucket end).
* A coin is skipped until it has at least 21 completed 4-hour bars.
* No state is kept: the stop price is rebuilt from ctx.entry_date. The entry
  bar is the 4-hour bar that ended just before the fill (fills are one minute
  after the bar end); stop = that bar's close - 2 x ATR(14) at that bar.
  If the entry bar (or the 14 true ranges ending at it) is no longer inside
  the lookback window (about 29 days of hourly bars), the stop cannot be
  rebuilt and only the 10-bar channel exit applies; for a trade that old the
  10-bar trailing exit sits far above the original stop.
* The stop is close-based, checked only at the 4-hour decision times.
* Entry is skipped if ATR is zero or NaN. Open positions are returned as None
  (kept, not resized); if nothing changes for either coin, None is returned.
* Gross exposure is at most 0.5 + 0.5 = 1.0 by construction.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLEEVE = 0.5
RISK_PER_TRADE = 0.01
STOP_ATR_MULT = 2.0
ATR_LEN = 14
ENTRY_LEN = 20
EXIT_LEN = 10
MIN_BARS = ENTRY_LEN + 1
HOURS_PER_BAR = 4

FOUR_H = pd.Timedelta(hours=HOURS_PER_BAR)
ONE_MIN = pd.Timedelta(minutes=1)


def _four_hour_bars(prices: pd.DataFrame, ticker: str) -> pd.DataFrame:
    """Aggregate hourly bars (indexed by end time) into completed 4-hour bars."""
    hourly = pd.DataFrame(
        {
            "high": prices["high"][ticker],
            "low": prices["low"][ticker],
            "close": prices["close"][ticker],
        }
    ).dropna()
    if hourly.empty:
        return hourly
    start = (hourly.index - ONE_MIN).floor("4h")
    grouped = hourly.groupby(start)
    bars = pd.DataFrame(
        {
            "high": grouped["high"].max(),
            "low": grouped["low"].min(),
            "close": grouped["close"].last(),
            "count": grouped["close"].size(),
        }
    )
    last_end = pd.Series(hourly.index, index=hourly.index).groupby(start).max()
    bars = bars.assign(last_end=last_end)
    if len(bars) > 0 and bars["count"].iloc[0] < HOURS_PER_BAR:
        bars = bars.iloc[1:]
    if len(bars) > 0 and bars["last_end"].iloc[-1] < bars.index[-1] + FOUR_H:
        bars = bars.iloc[:-1]
    return bars


def _atr(bars: pd.DataFrame) -> pd.Series:
    prev = bars["close"].shift(1)
    tr = pd.concat(
        [
            bars["high"] - bars["low"],
            (bars["high"] - prev).abs(),
            (bars["low"] - prev).abs(),
        ],
        axis=1,
    ).max(axis=1, skipna=False)
    return tr.rolling(ATR_LEN).mean()


def _align_ts(ts: pd.Timestamp, index: pd.DatetimeIndex) -> pd.Timestamp:
    """Make ts comparable with index (crypto times are UTC)."""
    ts = pd.Timestamp(ts)
    if index.tz is None:
        return ts.tz_convert("UTC").tz_localize(None) if ts.tzinfo is not None else ts
    return ts.tz_localize("UTC") if ts.tzinfo is None else ts


def _stop_price(bars: pd.DataFrame, atr: pd.Series, entry_ts: pd.Timestamp | None) -> float | None:
    """Rebuild the stop recorded at entry: entry bar close - 2 x ATR at that bar."""
    if entry_ts is None or len(bars) == 0:
        return None
    entry_ts = _align_ts(entry_ts, bars.index)
    ends = bars.index + FOUR_H
    positions = np.flatnonzero(ends <= entry_ts)
    if positions.size == 0:
        return None
    k = int(positions[-1])
    if entry_ts - ends[k] >= FOUR_H:
        return None  # the entry bar is older than the window
    a = float(atr.iloc[k])
    c = float(bars["close"].iloc[k])
    if not (math.isfinite(a) and math.isfinite(c)):
        return None
    return c - STOP_ATR_MULT * a


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "I"
    decision_times = ["04:00", "08:00", "12:00", "16:00", "20:00", "close"]
    bar = "60Min"
    fields = ["high", "low", "close"]
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for ticker in self.universe:
            out[ticker] = None
            bars = _four_hour_bars(prices, ticker)
            if len(bars) < MIN_BARS:
                continue
            atr = _atr(bars)
            close = float(bars["close"].iloc[-1])
            if ctx.holdings.get(ticker, 0.0) > 0.0:
                channel_low = float(bars["low"].iloc[-(EXIT_LEN + 1):-1].min())
                exit_now = close < channel_low
                stop = _stop_price(bars, atr, ctx.entry_date.get(ticker))
                if stop is not None and close <= stop:
                    exit_now = True
                if exit_now:
                    out[ticker] = 0.0
                    changed = True
            else:
                channel_high = float(bars["high"].iloc[-(ENTRY_LEN + 1):-1].max())
                a = float(atr.iloc[-1])
                if close > channel_high and math.isfinite(a) and a > 0.0 and close > 0.0:
                    fraction = min(1.0, RISK_PER_TRADE / (STOP_ATR_MULT * a / close))
                    out[ticker] = float(SLEEVE * fraction)
                    changed = True
        return out if changed else None
