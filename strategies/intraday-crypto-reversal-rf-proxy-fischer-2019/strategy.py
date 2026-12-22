"""Intraday cross-sectional crypto reversal (random-forest statarb proxy).

Paper: Fischer, T. G., Krauss, C. and Deinert, A. (2019), "Statistical
Arbitrage in Cryptocurrency Markets", Journal of Risk and Financial
Management 12(1), 31. doi:10.3390/jrfm12010031

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, LTC-USD, using 60-minute bars from Coinbase
   1-minute data. Decision times are every two hours UTC: 02:00, 04:00, ...,
   22:00 and 'close' (24:00). Orders fill one minute after the decision.
2. At each decision time, for each coin compute r1 = return over the last 60
   minutes and r2 = return over the last 120 minutes (close to close).
   Score = 0.5*r1 + 0.5*r2.
3. Rank the three coins by score. Go long the coin with the lowest score at
   weight +0.5 and short the coin with the highest score at weight -0.5. The
   middle coin has weight 0. Gross exposure is 1.
4. Hold until the next decision time (120 minutes), then recompute and replace
   all positions with the new targets. The strategy is always invested, with
   no stops.
5. The strategy is market-neutral by construction (dollar-neutral long/short).

Implementation notes
* Bars are indexed by their end time and only completed bars are passed in,
  so at a decision on an even hour the last row is the bar ending at that
  hour (at 'close', the bar ending 24:00 UTC). r1 compares the last close
  with the close one bar earlier, r2 with the close two bars earlier.
* If any coin lacks a usable price in the last three bars (missing, NaN or
  non-positive), the previous positions are kept (return None).
* Ties in the score are broken alphabetically by ticker (sort on
  (score, ticker)): the first is long, the last is short.
* Rule 4 says to replace all positions at every decision, so the full target
  weights are sent each time (this also resets drift), even when the ranking
  is unchanged.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEIGHT = 0.5
SHORT_WEIGHT = -0.5
W_R1 = 0.5
W_R2 = 0.5


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    decision_times = [f"{h:02d}:00" for h in range(2, 24, 2)] + ["close"]
    bar = "60Min"
    fields = ["close"]
    lookback = 6

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < 3:
            return None
        scores: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                return None
            p0 = float(prices[t].iloc[-1])
            p1 = float(prices[t].iloc[-2])
            p2 = float(prices[t].iloc[-3])
            if not all(math.isfinite(x) and x > 0.0 for x in (p0, p1, p2)):
                return None
            r1 = p0 / p1 - 1.0
            r2 = p0 / p2 - 1.0
            scores[t] = W_R1 * r1 + W_R2 * r2

        ranked = sorted(self.universe, key=lambda t: (scores[t], t))
        out = {t: 0.0 for t in self.universe}
        out[ranked[0]] = LONG_WEIGHT
        out[ranked[-1]] = SHORT_WEIGHT
        return out
