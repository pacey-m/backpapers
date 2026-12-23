"""Buying the dip on SPY with Connors RSI(2).

Paper: Klimsa, J. (2026), "Buying the Dip versus Holding and Trend Following:
Evidence from the S&P 500, 1999-2026", SSRN working paper.
doi:10.2139/ssrn.7813878

Rules (meta.json "rules"):
1. Compute the 2-day RSI of SPY's adjusted close each session with Wilder
   smoothing (alpha = 1/2): RSI = 100 - 100/(1 + avgGain/avgLoss), seeded with
   a simple average over the first 2 changes.
2. Entry: when flat and the RSI(2) at the close is below 10, target weight +1.0
   in SPY (fills at the next session's close).
3. Exit: while long, when RSI(2) closes above 70, target weight 0 (cash).
4. On other days return no change (hold the current position).
5. No shorting and no leverage. Cash earns nothing. The strategy is expected to
   be invested only a small share of days (roughly 5-15%) and out of the market
   the rest of the time.

Implementation notes
* The RSI is warmed up over the whole window passed in (lookback = 300
  sessions): the averages are seeded with the simple mean of the first 2 price
  changes in the window, then updated recursively with alpha = 1/2. With
  alpha = 1/2 the seed's influence vanishes after a few sessions, so the result
  is effectively independent of where the window starts.
* If avgLoss is 0, RSI = 100 (or 50 when avgGain is also 0, i.e. no price
  movement at all over the smoothing horizon).
* The position state is read from ctx.holdings (long if SPY's weight > 0).
* If the RSI cannot be computed (fewer than 3 prices) or is NaN, no signal
  fires and the current position is kept (return None); in practice this means
  staying flat.
* Signals are evaluated on daily closes only.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
RSI_PERIOD = 2
ENTRY_BELOW = 10.0
EXIT_ABOVE = 70.0
LONG_WEIGHT = 1.0


def wilder_rsi(close: pd.Series, period: int) -> float:
    """Latest Wilder RSI of ``close``, seeded with a simple average of the first ``period`` changes."""
    values = close.dropna().to_numpy(dtype=float)
    if len(values) < period + 1:
        return math.nan
    changes = np.diff(values)
    gains = np.clip(changes, 0.0, None)
    losses = np.clip(-changes, 0.0, None)
    avg_gain = float(gains[:period].mean())
    avg_loss = float(losses[:period].mean())
    alpha = 1.0 / period
    for g, l in zip(gains[period:], losses[period:]):
        avg_gain = (1.0 - alpha) * avg_gain + alpha * float(g)
        avg_loss = (1.0 - alpha) * avg_loss + alpha * float(l)
    if avg_loss == 0.0:
        return 50.0 if avg_gain == 0.0 else 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        rsi = wilder_rsi(prices[TICKER], RSI_PERIOD)
        if not math.isfinite(rsi):
            return None
        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if not is_long and rsi < ENTRY_BELOW:
            return {TICKER: LONG_WEIGHT}
        if is_long and rsi > EXIT_ABOVE:
            return {TICKER: 0.0}
        return None
