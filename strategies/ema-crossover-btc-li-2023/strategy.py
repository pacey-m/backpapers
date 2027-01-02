"""Bitcoin EMA 28/59 crossover (long or cash).

Paper: Li, W., Wang, X., Wang, Z. and Yang, M. (2023), "Profitability and
Data-Snooping Tests of Four Technical Trade Strategies for Cryptocurrency Pair
BTC/USDT and ETH/USDT in Cryptocurrency Markets During 2022-2023", Journal of
Accounting and Finance 23(4). doi:10.33423/jaf.v23i4.6453

Rules (meta.json "rules"):
1. Trade a single asset, Bitcoin (BTC-USD), using daily closing prices; evaluate
   the signal every calendar day (UTC).
2. On each day t, compute two exponential moving averages of the daily close up
   to and including t, with spans of 28 days (fast) and 59 days (slow). Each uses
   the recursion EMA_t = a * close_t + (1 - a) * EMA_(t-1) with
   a = 2 / (1 + span), run over all history available and seeded with the simple
   average of the first span closes (the seed is our choice).
3. If the fast EMA is above the slow EMA, the position is long Bitcoin. If the
   fast EMA is below the slow EMA, the position is cash. There is no short
   selling, no percentage band and no waiting period for confirmation. If the two
   are exactly equal, keep the current position (our choice).
4. A long position is 100% of NAV (weight 1.0) and a cash position is weight 0.
   On days when the signal does not change, make no trade. The rule is expected
   to be out of the market a substantial part of the time, very roughly 40 to 50%
   (our estimate).
5. The decision uses only closes known on day t, and the order is filled at the
   next day's close.

Implementation notes
* expanding = True: ``prices`` holds every day since the engine's history begins,
  so "all history available" means from that first day.
* Missing closes are dropped before the averages are computed.
* With fewer than 59 closes there is no signal and the position stays in cash.
* The position follows the current order of the two averages, without waiting for
  a fresh crossing. None ("no change") is returned whenever the target equals the
  position already held.
* The one-day execution lag is applied by the engine.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
FAST_SPAN = 28
SLOW_SPAN = 59
LONG_WEIGHT = 1.0


def _latest_ema(close: np.ndarray, span: int) -> float:
    """Latest EMA, seeded with the simple average of the first ``span`` closes."""
    seeded = close[span - 1:].copy()
    seeded[0] = close[:span].mean()
    alpha = 2.0 / (1.0 + span)
    return float(pd.Series(seeded).ewm(alpha=alpha, adjust=False).mean().iloc[-1])


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = SLOW_SPAN
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna().to_numpy(dtype=float)
        if len(close) < SLOW_SPAN:
            return None

        fast = _latest_ema(close, FAST_SPAN)
        slow = _latest_ema(close, SLOW_SPAN)
        held = ctx.holdings.get(TICKER, 0.0) > 0.0

        if fast > slow and not held:
            return {TICKER: LONG_WEIGHT}
        if fast < slow and held:
            return {TICKER: 0.0}
        return None
