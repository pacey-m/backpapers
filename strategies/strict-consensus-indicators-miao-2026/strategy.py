"""RSI(14) oversold mean reversion in four equity markets.

Paper: Miao, X. (2026), "Accessibility-Driven Consensus in Trading Signals: A
Strict Intersection Approach from Global Financial Apps", Modern Economics &
Management Forum 7(6). doi:10.32629/memf.v7i6.5722

Rules (meta.json "rules"):
1. The portfolio has four equal slices of 25% of NAV, one each for SPY, ASHR,
   EWH and VGK (our choice). Each slice is either long its ETF or in cash. There
   are no short positions and no leverage.
2. At each daily close, compute each ETF's 14-day RSI from adjusted closes using
   Wilder's smoothing (our choice). Daily gains are max(change, 0) and daily
   losses are max(-change, 0). Seed the average gain and loss with the simple
   mean of the first 14 changes in the available history, then update each as
   (13 x previous + current) / 14. RSI = 100 - 100 / (1 + average gain /
   average loss), and RSI = 100 if the average loss is zero.
3. Entry: if an ETF's slice is in cash and its RSI is strictly below 30, buy it
   with a 25% weight. The condition is the RSI level, not a crossing.
4. Exit: if an ETF is held and its RSI is strictly above 50, sell it and leave
   the slice in cash. Otherwise keep holding, with no stop-loss, profit target
   or time limit.
5. Decide every session and trade only when at least one ETF has an entry or
   exit signal. On other days make no change. When trading, set every held or
   newly entered ETF to 25% and all others to 0 (our choice). The strategy
   starts fully in cash and is expected to be out of the market most of the time.

Implementation notes
* "Available history" is the window passed in (lookback = 700 sessions). Each
  ETF's RSI uses its own non-missing closes.
* An ETF with fewer than 15 closes, or with both average gain and average loss
  equal to zero, gives no signal.
* Whether a slice is held is read from ctx.holdings, not replayed from past
  signals.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RSI_PERIOD = 14
ENTRY_BELOW = 30.0
EXIT_ABOVE = 50.0
SLICE = 0.25


def wilder_rsi(closes: pd.Series) -> float | None:
    """Latest Wilder RSI of ``closes``, or None when it is undefined."""
    changes = closes.diff().iloc[1:]
    if len(changes) < RSI_PERIOD:
        return None
    gains = changes.clip(lower=0.0).tolist()
    losses = (-changes).clip(lower=0.0).tolist()
    avg_gain = sum(gains[:RSI_PERIOD]) / RSI_PERIOD
    avg_loss = sum(losses[:RSI_PERIOD]) / RSI_PERIOD
    for gain, loss in zip(gains[RSI_PERIOD:], losses[RSI_PERIOD:]):
        avg_gain = ((RSI_PERIOD - 1) * avg_gain + gain) / RSI_PERIOD
        avg_loss = ((RSI_PERIOD - 1) * avg_loss + loss) / RSI_PERIOD
    if avg_loss == 0.0:
        return None if avg_gain == 0.0 else 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


class Strategy(BaseStrategy):
    universe = ["SPY", "ASHR", "EWH", "VGK"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = {t for t in self.universe if ctx.holdings.get(t, 0.0) > 0.0}
        target = set(held)
        for ticker in self.universe:
            rsi = wilder_rsi(prices[ticker].dropna())
            if rsi is None:
                continue
            if ticker not in held and rsi < ENTRY_BELOW:
                target.add(ticker)
            elif ticker in held and rsi > EXIT_ABOVE:
                target.discard(ticker)
        if target == held:
            return None
        return {t: (SLICE if t in target else 0.0) for t in self.universe}
