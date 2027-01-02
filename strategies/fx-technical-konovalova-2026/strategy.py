"""Moving-average crossover on the major currency pairs.

Paper: Konovalova, M. E., Kuzmina, O. Yu., Lotoreva, N. N., Kshnyakina, M. S.
and Slesarenko, E. V. (2026), "Evaluating the Effectiveness of Speculative
Strategies Used by Retail Investors in the Forex Market", Economics and
Innovation Management, 66-75. doi:10.26730/2587-5574-2026-4-66-75

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, USD_JPY, USD_CHF, AUD_USD, USD_CAD and NZD_USD,
   using daily closing rates. Decisions are made at every daily close (each
   weekday session).
2. For each pair, compute the simple moving average of the last 20 daily closes
   (SMA20) and of the last 50 daily closes (SMA50), both including the decision
   day's close.
3. The pair's direction is +1 (long the base currency) if SMA20 is above SMA50,
   -1 (short) if SMA20 is below SMA50, and 0 if they are equal or the pair has
   fewer than 50 closes.
4. Each pair's target weight is its direction times 1/7 of NAV, so gross
   exposure is at most 1 (no added leverage).
5. There are no stop-losses, profit targets or other filters: a position is held
   until the two averages cross the other way, when it is reversed.

Implementation notes
* The averages use each pair's last 20 and 50 non-missing closes.
* The full target weights are returned on every daily decision, so a position
  that has drifted with its price is brought back to 1/7 of NAV (rule 4). Its
  direction changes only when the relation between the two averages changes.
* The two averages are compared directly; an exact tie gives zero weight.
* The interest-rate differential (ctx.carry) is not used in the signal.
* lookback = 80 weekdays leaves room for missing closes above the 50 needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_WINDOW = 20
SLOW_WINDOW = 50
SLICE = 1.0 / 7.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "GBP_USD",
        "USD_JPY",
        "USD_CHF",
        "AUD_USD",
        "USD_CAD",
        "NZD_USD",
    ]
    rebalance = "D"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets: dict[str, float] = {}
        for pair in self.universe:
            closes = prices[pair].dropna()
            if len(closes) < SLOW_WINDOW:
                targets[pair] = 0.0
                continue
            fast = float(closes.iloc[-FAST_WINDOW:].mean())
            slow = float(closes.iloc[-SLOW_WINDOW:].mean())
            if fast > slow:
                targets[pair] = SLICE
            elif fast < slow:
                targets[pair] = -SLICE
            else:
                targets[pair] = 0.0
        return targets
