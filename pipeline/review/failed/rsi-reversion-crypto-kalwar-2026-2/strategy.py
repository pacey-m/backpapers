"""4-hour RSI oversold bounce on Bitcoin and Ether.

Paper: Kalwar, M. A. (2026), "Simple Rule-Based Trading Strategies on Bitcoin and
Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and
Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot", Zenodo.
doi:10.5281/zenodo.24689182

Rules (meta.json "rules"):
1. Each coin (BTC-USD, ETH-USD) is handled independently and is either long or
   flat; there are no short positions.
2. Decisions are made every hour, at 01:00, 02:00, ..., 23:00 UTC and at the
   close (24:00 UTC), using 60-minute bars. Orders fill one minute after the
   decision.
3. 4-hour bars are built from the 60-minute bars in blocks aligned to 00:00 UTC
   (00-04, 04-08, 08-12, 12-16, 16-20, 20-24): high is the highest high, low the
   lowest low, close the last close. Only completed blocks are used.
4. RSI is the 14-bar Wilder RSI of 4-hour closes (average gain and average loss
   smoothed with factor 1/14). ATR is the 14-bar Wilder average of the true range
   of the 4-hour bars. Both are computed over the most recent 500 completed
   4-hour bars; no trade is made with fewer than 200.
5. Entry, checked only at 4-hour boundaries (04:00, 08:00, 12:00, 16:00, 20:00
   and the close): if the coin is flat and the RSI of the just-completed 4-hour
   bar is below 30, buy it.
6. Position size at entry: the stop distance is 2 x ATR at the signal bar. The
   weight is 0.01 x (signal bar close) / (2 x ATR), a risk of 1% of NAV to the
   stop, capped at 0.50 of NAV per coin. The weight is fixed at entry and not
   resized while the position is open.
7. Stop-loss, checked at every hourly decision: the stop level is the entry price
   minus 2 x ATR, with ATR taken from the signal bar of that trade. If the low of
   any completed 60-minute bar since entry is at or below the stop level, sell the
   whole position.
8. Signal exit, checked only at 4-hour boundaries: if the coin is held and the RSI
   of the just-completed 4-hour bar is above 50, sell the whole position.
9. After any exit the coin can be bought again at a later 4-hour boundary if the
   entry condition holds, but not at the same decision as the exit.
10. On decisions where neither coin has an entry or exit, make no change. Capital
    not invested stays in cash.

Implementation notes
* Hourly bars are indexed by their END time, so a bar belongs to the block ending
  at its end time rounded up to a multiple of 4 hours. A block with missing hours
  is built from the hours available once its end time has passed. If a whole
  block is missing, there is no just-completed bar and no signal is acted on.
* Wilder averages are seeded with the simple mean of the first 14 values. RSI is
  100 when the average loss is 0, and 50 if both averages are 0.
* The signal bar of an open trade is the last block ending at or before the entry
  time rounded down to 4 hours. Its ATR is recomputed on each decision.
* "Since entry" means hourly bars that start at or after the entry fill, so the
  hour in which the order filled is not checked. The stop is checked once an hour
  and filled at the market, not inside the bar at the stop price.
* A coin that does not trade gets None, so it is never resized.
* lookback = 2500 hourly bars: 500 blocks plus room for the signal bar of a trade
  that has been open for a while.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BLOCK_HOURS = 4
BLOCK = "4h"
PERIOD = 14
WINDOW_BARS = 500
MIN_BARS = 200
ENTRY_RSI = 30.0
EXIT_RSI = 50.0
STOP_ATR = 2.0
RISK = 0.01
MAX_WEIGHT = 0.50
HOUR = pd.Timedelta(hours=1)


def _four_hour_bars(prices: pd.DataFrame, ticker: str, until: pd.Timestamp) -> pd.DataFrame:
    """The most recent completed 4-hour bars ending at or before ``until``."""
    hourly = pd.DataFrame({f: prices[f][ticker] for f in ("high", "low", "close")}).dropna()
    blocks = hourly.groupby(hourly.index.ceil(BLOCK)).agg(
        {"high": "max", "low": "min", "close": "last"}
    )
    return blocks.loc[blocks.index <= until].iloc[-WINDOW_BARS:]


def _wilder(values: np.ndarray) -> float:
    """Last value of Wilder's average, seeded with the mean of the first PERIOD values."""
    seeded = np.concatenate(([values[:PERIOD].mean()], values[PERIOD:]))
    return float(pd.Series(seeded).ewm(alpha=1.0 / PERIOD, adjust=False).mean().iloc[-1])


def _rsi(bars: pd.DataFrame) -> float:
    change = np.diff(bars["close"].to_numpy(dtype=float))
    gain = _wilder(np.maximum(change, 0.0))
    loss = _wilder(np.maximum(-change, 0.0))
    if loss == 0.0:
        return 100.0 if gain > 0.0 else 50.0
    return 100.0 - 100.0 / (1.0 + gain / loss)


def _atr(bars: pd.DataFrame) -> float:
    high = bars["high"].to_numpy(dtype=float)[1:]
    low = bars["low"].to_numpy(dtype=float)[1:]
    previous = bars["close"].to_numpy(dtype=float)[:-1]
    true_range = np.maximum(high - low, np.maximum(np.abs(high - previous), np.abs(low - previous)))
    return _wilder(true_range)


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "I"
    decision_times = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["high", "low", "close"]
    lookback = 2500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        decision_time = ctx.time.ceil("h")
        boundary = decision_time.hour % BLOCK_HOURS == 0

        target: dict[str, float | None] = {t: None for t in self.universe}
        traded = False
        for ticker in self.universe:
            if ticker in ctx.holdings:
                if self._exit(prices, ctx, ticker, decision_time, boundary):
                    target[ticker] = 0.0
                    traded = True
            elif boundary:
                weight = self._entry_weight(prices, ticker, decision_time)
                if weight is not None:
                    target[ticker] = weight
                    traded = True
        return target if traded else None

    def _entry_weight(
        self, prices: pd.DataFrame, ticker: str, decision_time: pd.Timestamp
    ) -> float | None:
        bars = _four_hour_bars(prices, ticker, decision_time)
        if len(bars) < MIN_BARS or bars.index[-1] != decision_time:
            return None
        if not _rsi(bars) < ENTRY_RSI:
            return None
        atr = _atr(bars)
        if not atr > 0.0:
            return None
        close = float(bars["close"].iloc[-1])
        return float(min(RISK * close / (STOP_ATR * atr), MAX_WEIGHT))

    def _exit(
        self,
        prices: pd.DataFrame,
        ctx: Context,
        ticker: str,
        decision_time: pd.Timestamp,
        boundary: bool,
    ) -> bool:
        entered = ctx.entry_date[ticker]

        # Stop-loss on the lows of hourly bars that started at or after the fill.
        low = prices["low"][ticker]
        since_entry = low.loc[low.index >= entered + HOUR]
        if len(since_entry) > 0:
            signal_bars = _four_hour_bars(prices, ticker, entered.floor(BLOCK))
            if len(signal_bars) > PERIOD:
                stop = ctx.entry_price[ticker] - STOP_ATR * _atr(signal_bars)
                if bool((since_entry <= stop).any()):
                    return True

        # Signal exit at 4-hour boundaries.
        if not boundary:
            return False
        bars = _four_hour_bars(prices, ticker, decision_time)
        if len(bars) < MIN_BARS or bars.index[-1] != decision_time:
            return False
        return _rsi(bars) > EXIT_RSI
