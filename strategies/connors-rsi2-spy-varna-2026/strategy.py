"""Connors RSI(2) dip buying on SPY.

Paper: Varna, R. (2026), "The Sharpe That Forgot the Cash: Claimed versus
Replicated Performance across 252 Systematic Strategies", Zenodo.
doi:10.5281/zenodo.25781296

Rules (meta.json "rules"):
1. Trade SPY only, long or flat, checking the signals at every daily close.
2. Compute the 2-period RSI of daily SPY closes with Wilder smoothing: average
   gains and average losses are each updated as (previous average x 1 + today's
   value) / 2, and RSI = 100 x average gain / (average gain + average loss)
   (our choice).
3. Trend filter: a new position may be opened only if today's close is above the
   simple average of the last 200 daily closes, including today (our choice).
4. Entry: when flat, if the trend filter holds and RSI(2) is below 10, set the
   SPY weight to 100% of NAV (threshold and sizing are our choice).
5. Exit: when long, if today's close is above the simple average of the last 5
   daily closes, including today, set the weight to 0 (our choice). There is no
   stop-loss, time limit or other exit, and a fall below the 200-day average
   does not by itself close the position.
6. On all other days make no change. While flat the capital stays in cash
   earning nothing; the strategy is expected to be out of the market most of the
   time, well over two thirds of sessions.

Implementation notes
* RSI uses all closes in the history window. The average gain and loss are
  seeded with the simple mean of the first 2 daily changes, then follow the
  Wilder recursion. If both averages are zero, RSI is 50.
* All comparisons are strict. No entry is made with fewer than 200 closes.
* The position is read from ctx.holdings. Orders fill at the next session's
  close, so an order has filled by the following decision. Only the exit is
  checked when long and only the entry when flat, so there is never an exit and
  re-entry on the same day.
* An open position is never resized: days without a signal return None.
* lookback = 260 sessions covers the 200-day average and lets the RSI settle.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
RSI_PERIOD = 2
ENTRY_RSI = 10.0
TREND_DAYS = 200
EXIT_DAYS = 5
POSITION = 1.0


def wilder_rsi(close: pd.Series) -> float:
    """RSI of the last close, with Wilder smoothing over the whole series."""
    change = close.diff().iloc[1:]
    gains = change.clip(lower=0.0).to_numpy()
    losses = (-change).clip(lower=0.0).to_numpy()
    avg_gain = float(gains[:RSI_PERIOD].mean())
    avg_loss = float(losses[:RSI_PERIOD].mean())
    for gain, loss in zip(gains[RSI_PERIOD:], losses[RSI_PERIOD:]):
        avg_gain = (avg_gain * (RSI_PERIOD - 1) + float(gain)) / RSI_PERIOD
        avg_loss = (avg_loss * (RSI_PERIOD - 1) + float(loss)) / RSI_PERIOD
    total = avg_gain + avg_loss
    if total == 0.0:
        return 50.0
    return 100.0 * avg_gain / total


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()

        if ctx.holdings.get(TICKER, 0.0) > 0.0:
            if len(close) >= EXIT_DAYS and close.iloc[-1] > close.iloc[-EXIT_DAYS:].mean():
                return {TICKER: 0.0}
            return None

        if len(close) < TREND_DAYS:
            return None
        in_uptrend = close.iloc[-1] > close.iloc[-TREND_DAYS:].mean()
        if in_uptrend and wilder_rsi(close) < ENTRY_RSI:
            return {TICKER: POSITION}
        return None
