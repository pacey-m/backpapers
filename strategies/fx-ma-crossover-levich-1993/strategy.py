"""Moving-average crossover on nine G10 currency pairs (long or short each pair).

Paper: Levich, R. M. and Thomas, L. R. (1993), "The significance of technical
trading-rule profits in the foreign exchange market: a bootstrap approach",
Journal of International Money and Finance 12(5), 451-474.

Rules (meta.json "rules"):
1. Every weekday, for each of the nine pairs against the US dollar, compare the
   5-day and the 20-day simple moving averages of the daily rate.
2. Fast average above the slow one: be long the pair; below: be short it.
3. Each pair gets 1/9 of NAV, so gross exposure is 100%. A position is only
   traded when its side changes ("no change" otherwise), so it is held until
   the averages cross again.
4. The rollover (interest-rate difference) is credited or charged each session
   by the engine; positions need no cash.

lookback = 25 sessions (20 for the slow average and a margin).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST = 5
SLOW = 20


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
    rebalance = "D"
    lookback = 25

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        fast = prices.iloc[-FAST:].mean()
        slow = prices.iloc[-SLOW:].mean()
        size = 1.0 / len(self.universe)
        out: dict[str, float | None] = {}
        for t in self.universe:
            if pd.isna(fast[t]) or pd.isna(slow[t]) or fast[t] == slow[t]:
                out[t] = None
                continue
            side = 1.0 if fast[t] > slow[t] else -1.0
            out[t] = None if ctx.holdings.get(t, 0.0) * side > 0 else side * size
        return out
