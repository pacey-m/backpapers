"""Turn of the month on major equity index ETFs (retail CFD re-test).

Paper: Radev, V. (2026), "What Survives at a Retail Broker? Four Published
Trading Anomalies Re-tested on CFD Data with Spread, Commission and Overnight
Financing", SSRN working paper. doi:10.2139/ssrn.7772040

Rules (meta.json "rules"):
1. Label every NYSE session by its position within its calendar month. Day -1
   is the last trading day of a month and day -2 the one before it. Day +1 is
   the first trading day of a month, +2 the second and +3 the third.
2. The target holding window covers the close-to-close returns of sessions -1,
   +1, +2 and +3. The position must therefore be held from the close of day -2
   to the close of day +3.
3. The engine fills trades at the next session's close, so the decision is made
   one session earlier. On each daily decision date t, look at the next NYSE
   session t+1. If t+1 is day -2, day -1, day +1 or day +2, the target is long.
   Otherwise the target is flat (all weights 0).
4. When long, give each of the 11 ETFs a weight of 1/11, for a gross exposure
   of 1.0. There is no leverage and no short position.
5. When flat, all capital sits in cash, which earns nothing.
6. Return the same target on consecutive long days. This avoids rebalancing
   trades inside the window beyond the drift back to equal weights; returning
   'no change' while already in the window is also acceptable.

Implementation notes
* The position of session t+1 is derived from the engine's NYSE calendar via
  ctx (the published schedule, so not look-ahead), with no holiday table:
    - t+1 is day -2  <=> ctx.sessions_left_in_month == 2
    - t+1 is day -1  <=> ctx.sessions_left_in_month == 1
    - t+1 is day +1  <=> ctx.sessions_left_in_month == 0 (t is the month's last)
    - t+1 is day +2  <=> ctx.session_of_month == 1 (t is the month's first;
      every month has more than two sessions, so t+1 is in the same month).
  Equivalently, the target is long when t is day -3, -2, -1 or +1.
* The same rule applies on the engine's forced first decision.
* On long days the full equal-weight target is returned (rule 6, first option).
* The engine guarantees no missing prices; as a safeguard, if an ETF's latest
  close is missing, the long weight is split equally across the ETFs that have
  a price (an ETF without a price gets 0).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = ["SPY", "QQQ", "DIA", "EWG", "EWU", "EWQ", "EWJ", "EWA", "FEZ", "EWP", "EWH"]
LONG_SESSIONS_LEFT = (0, 1, 2)  # t is day -1, -2 or -3, so t+1 is day +1, -1 or -2
LONG_SESSION_OF_MONTH = 1       # t is day +1, so t+1 is day +2


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        long = (
            ctx.sessions_left_in_month in LONG_SESSIONS_LEFT
            or ctx.session_of_month == LONG_SESSION_OF_MONTH
        )
        if not long:
            return {t: 0.0 for t in self.universe}

        last = prices.iloc[-1]
        priced = [
            t for t in self.universe
            if t in last.index and math.isfinite(float(last[t])) and float(last[t]) > 0.0
        ]
        if not priced:
            return {t: 0.0 for t in self.universe}
        w = 1.0 / len(priced)
        return {t: (w if t in priced else 0.0) for t in self.universe}
