"""Bitcoin 20/10 Donchian channel breakout.

Paper: Varna, R. (2026), "The Sharpe That Forgot the Cash: Claimed versus
Replicated Performance across 252 Systematic Strategies", Zenodo.
doi:10.5281/zenodo.25781296

Rules (meta.json "rules"):
1. Trade BTC-USD only, deciding once a day on the daily close (24:00 UTC),
   weekends included.
2. On each decision day t, set the upper channel to the highest daily close of
   the 20 days before t, and the lower channel to the lowest daily close of the
   10 days before t. Day t is excluded from both (closing prices rather than
   intraday highs and lows: our choice).
3. Entry: if the strategy is in cash and the close of day t is strictly above the
   upper channel, go long with a weight of 1.0, which is 100% of NAV (full
   weight: our choice).
4. Exit: if the strategy is long and the close of day t is strictly below the
   lower channel, sell everything and hold cash, which earns nothing. The
   strategy never goes short.
5. On all other days keep the existing position unchanged, with no volatility
   scaling, stop or other filter. The strategy is expected to be in cash for a
   large part of the time, roughly 40% to 60% of days (our estimate).

Implementation notes
* A close cannot be above the upper channel and below the lower one on the same
  day, so the rule's position is set by the most recent entry or exit signal:
  long after an entry, in cash after an exit. Replaying the window this way also
  covers the first decision, which may fall long after an earlier breakout.
* Signals are tested only on days with at least 20 prior closes in the window.
  If the window holds no signal at all, the position is kept as it is.
* A trade is sent only when that position differs from ctx.holdings; otherwise
  the method returns None, so an open position is not rebalanced.
* The exit is checked on daily closes only.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
ENTRY_DAYS = 20
EXIT_DAYS = 10
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER]
        prior = close.shift(1)
        upper = prior.rolling(ENTRY_DAYS).max()
        lower = prior.rolling(EXIT_DAYS).min()

        entry = close > upper
        leave = (close < lower) & upper.notna()
        signals = pd.Series(
            np.where(entry, 1.0, np.where(leave, 0.0, np.nan)), index=close.index
        ).dropna()
        if signals.empty:
            return None

        want_long = bool(signals.iloc[-1] == 1.0)
        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if want_long == is_long:
            return None
        return {TICKER: LONG_WEIGHT if want_long else 0.0}
