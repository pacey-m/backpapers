"""Volatility timing of the UK equity market (EWU).

Paper: Foran, J. and O'Sullivan, N. (2017), "Mutual fund skill in timing market
volatility and liquidity", International Journal of Finance & Economics.
doi:10.1002/ijfe.1580

Rules (meta.json "rules"):
1. Use the adjusted daily closes of EWU. Daily return
   r(t) = close(t) / close(t-1) - 1.
2. Estimate conditional variance with an exponentially weighted recursion with
   decay 0.94: v(t) = 0.94 * v(t-1) + 0.06 * r(t)^2, with no mean subtracted.
   Start it on all available history (up to about 700 sessions), setting the
   first value to the mean of the first 60 squared returns and running the
   recursion from the 61st return onward.
3. Conditional volatility s(t) is the square root of v(t).
4. At each month-end, define normal volatility as the simple average of s over
   the last 504 sessions, including the current one.
5. If s on the month-end date is at or below normal volatility, set the EWU
   weight to 1.0 (100% of NAV).
6. If s is above normal volatility, set the EWU weight to 0 and hold everything
   in cash.
7. If fewer than 504 values of s are available, hold cash.
8. No leverage and no short positions. The rule is expected to be out of the
   market roughly a third of the time or more.

Implementation notes
* Missing prices are dropped before returns are computed.
* The seed (mean of the first 60 squared returns) only starts the recursion and
  is not counted as a value of s. The values of s run from the 61st return
  onward, so at least 565 prices are needed to have 504 of them.
* lookback = 700 sessions. The recursion is recomputed from scratch on each call.
* The engine's one forced initial decision is not a month-end; the same test is
  applied to the latest close there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWU"
DECAY = 0.94
SEED_RETURNS = 60
AVERAGE_SESSIONS = 504


class Strategy(BaseStrategy):
    universe = ["EWU"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        squared = (close / close.shift(1) - 1.0).dropna() ** 2
        if len(squared) < SEED_RETURNS + AVERAGE_SESSIONS:
            return {TICKER: 0.0}

        # With adjust=False the first element is the starting value, and each
        # later one is DECAY * previous + (1 - DECAY) * squared return.
        seed = float(squared.iloc[:SEED_RETURNS].mean())
        inputs = pd.Series(np.concatenate(([seed], squared.iloc[SEED_RETURNS:].to_numpy())))
        variance = inputs.ewm(alpha=1.0 - DECAY, adjust=False).mean().iloc[1:]
        vol = np.sqrt(variance)

        current = float(vol.iloc[-1])
        normal = float(vol.iloc[-AVERAGE_SESSIONS:].mean())
        return {TICKER: 1.0 if current <= normal else 0.0}
