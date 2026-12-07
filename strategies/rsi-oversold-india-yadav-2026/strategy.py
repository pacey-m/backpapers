"""RSI 30/55 oversold reversal on Indian equities (INDA).

Paper: Yadav, A. and Shewale, B. (2026), "Do Simple Trading Rules Survive Out
of Sample? Evidence On Backtest Overfitting and Trading Costs from Indian Equity
Indices, With Lessons for No-Code Backtesting Platforms", Iconic Research and
Engineering Journals 10(5), 6636-6651. doi:10.64388/ire1725814

Rules (meta.json "rules"):
1. Universe: INDA only. The strategy is either 100% long INDA or 100% in cash
   (cash earns nothing). It never shorts and never uses leverage.
2. Each session, compute the 14-day RSI of INDA's adjusted daily closes with
   Wilder's smoothing. Daily change d = close(t) - close(t-1). Gain = max(d, 0)
   and loss = max(-d, 0). The first average gain and average loss are the
   simple means over the first 14 changes. After that,
   avg = (13 * previous avg + today's value) / 14.
   RSI = 100 - 100 / (1 + avg_gain / avg_loss). Set RSI = 100 when avg_loss is 0.
3. Entry: if the strategy is in cash and today's RSI is strictly below 30, set
   the target weight of INDA to 1.0.
4. Exit: if the strategy is long and today's RSI is strictly above 55, set the
   target weight of INDA to 0 (all cash).
5. On all other days, return no change: keep holding if long, stay in cash if flat.
6. Signals use the close of the decision day. The engine fills trades at the
   next session's close.

Implementation notes
* The long/flat state in rules 3-5 is read from ctx.holdings (the actual
  position), as the engine contract prescribes. The extraction step suggested
  replaying the rule over the window instead; because the entry (< 30) and exit
  (> 55) zones do not overlap, both give the same decisions once the strategy is
  running, and reading the real position is the literal reading of "if the
  strategy is in cash / is long". The strategy therefore starts flat and waits
  for the first RSI < 30.
* The Wilder RSI is seeded with the simple means of the first 14 changes in the
  window passed in, then smoothed recursively to the decision date. lookback =
  300 sessions gives about 285 smoothing steps, so the seed's influence is
  negligible ((13/14)^285 < 1e-9) and the result does not depend on the window.
* If fewer than 15 valid closes are available the RSI is undefined and the
  strategy returns no change.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
RSI_PERIOD = 14
ENTRY_RSI = 30.0
EXIT_RSI = 55.0


def wilder_rsi(closes: np.ndarray, period: int) -> float | None:
    """Latest Wilder RSI of a 1-D array of closes, or None if undefined."""
    if len(closes) < period + 1:
        return None
    d = np.diff(closes)
    gains = np.maximum(d, 0.0)
    losses = np.maximum(-d, 0.0)
    avg_gain = float(gains[:period].mean())
    avg_loss = float(losses[:period].mean())
    for g, l in zip(gains[period:], losses[period:]):
        avg_gain = ((period - 1) * avg_gain + float(g)) / period
        avg_loss = ((period - 1) * avg_loss + float(l)) / period
    if avg_loss == 0.0:
        return 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna().to_numpy(dtype=float)
        rsi = wilder_rsi(closes, RSI_PERIOD)
        if rsi is None or not np.isfinite(rsi):
            return None

        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if not is_long and rsi < ENTRY_RSI:
            return {TICKER: 1.0}
        if is_long and rsi > EXIT_RSI:
            return {TICKER: 0.0}
        return None
