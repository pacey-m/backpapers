"""SPY 50/200-session moving-average crossover vs cash.

Paper: Wu, J. (2026), "Win Rate and Net Profitability in Three Stock Market
ETF Trading Rules", SSRN working paper. doi:10.2139/ssrn.7772938

Rules (meta.json "rules"):
1. Universe: SPY only. Decisions are made at the close of every NYSE session.
2. On each decision date, compute the 50-session simple moving average of SPY
   adjusted closes (today's close and the 49 before it) and the 200-session
   simple moving average (today's close and the 199 before it).
3. If the 50-session average is strictly above the 200-session average, the
   target weight in SPY is 1.0 (100% of NAV). Otherwise the target weight is 0
   and the whole portfolio is held as uninvested cash, which earns nothing.
4. Return a new target only when the signal state changes from the previous
   session; otherwise make no change. The engine executes trades at the next
   session's close, which supplies the paper's one-session execution delay.
5. No leverage, no shorting, no stop-loss or profit target.

Implementation notes
* The previous session's signal is recomputed from the window (the same two
  averages ending one row earlier), so no state is kept between calls.
* A tie (50-session average equal to the 200-session average) counts as cash.
* First decision: the strategy keeps no state, so it cannot tell when it is
  called for the first time. It therefore also sends the target when
  ctx.holdings disagrees with today's signal (in SPY while the signal says
  cash, or in cash while it says SPY). This sets the initial position from the
  current signal state. After that the holdings follow the signal, so the
  only trades are the ones on signal flips. On all other days it returns None
  (no change), so the SPY position drifts with its price and is never
  rebalanced.
* lookback = 210 rows: 201 closes are needed for yesterday's 200-session
  average plus today's.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
FAST = 50
SLOW = 200
LONG_WEIGHT = 1.0


def _signal(close: pd.Series) -> bool | None:
    """True if the 50-session SMA is strictly above the 200-session SMA."""
    if len(close) < SLOW:
        return None
    window = close.iloc[-SLOW:]
    if window.isna().any():
        return None
    fast = float(window.iloc[-FAST:].mean())
    slow = float(window.mean())
    return fast > slow


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 210

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER]
        today = _signal(close)
        if today is None:
            return None
        yesterday = _signal(close.iloc[:-1])
        target = {TICKER: LONG_WEIGHT if today else 0.0}

        if yesterday is not None and today != yesterday:
            return target

        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if held != today:
            return target
        return None
