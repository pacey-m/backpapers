"""Moving-average crossover long/short on four equity index ETFs.

Paper: Biondo, A. E., Pluchino, A., Rapisarda, A. and Helbing, D. (2013),
"Are Random Trading Strategies More Successful than Technical Ones?",
PLoS ONE. doi:10.1371/journal.pone.0068344

Rules (meta.json "rules"):
1. Each of the four ETFs (SPY, EWU, EWG, EWI) gets a slot of 25% of NAV.
2. At each daily decision date compute the 50-session and 200-session simple
   moving averages of the adjusted close, including the current close.
3. If the 50-day average is above the 200-day average, the target weight is
   +0.25 (long); otherwise it is -0.25 (short).
4. Weights are recomputed every session; gross exposure is 100% and no cash
   earns interest.
5. No decision is made until 200 sessions of history are available.

Implementation notes
* "Recomputed every session" is read literally: the full target (+/-0.25 per
  ETF) is returned on every session, so drifted positions are reset to exactly
  25% each day.
* A tie (SMA50 equal to SMA200) falls under "otherwise" and is short.
* With fewer than 200 rows of history the strategy returns None (no decision,
  so nothing is traded). lookback = 260 always holds 200 sessions once the
  engine's warm-up is filled.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST = 50
SLOW = 200
SLOT = 0.25


class Strategy(BaseStrategy):
    universe = ["SPY", "EWU", "EWG", "EWI"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < SLOW:
            return None
        fast = prices.iloc[-FAST:].mean()
        slow = prices.iloc[-SLOW:].mean()
        return {t: (SLOT if fast[t] > slow[t] else -SLOT) for t in self.universe}
