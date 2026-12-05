"""Quarterly losers rotation among single-country equity ETFs.

Paper: Veksler, V., Puppala, S. and Pinsky, E. (2026), "Avoid the Winners?
Momentum and Reversal Among Single-Market Equity ETFs", International Journal
of Financial Studies. doi:10.3390/ijfs14120345

Rules (meta.json "rules"):
1. The universe is the fifteen country ETFs listed in instruments.
2. Decisions are made only at the last session of March, June, September and
   December. At every other month-end, return 'no change'.
3. At each decision date, compute each ETF's formation return as its adjusted
   close on the decision date divided by its adjusted close 63 sessions
   earlier, minus 1.
4. Rank the fifteen ETFs by formation return. Select the five with the lowest
   returns (the Losers).
5. Give each selected ETF a weight of 20% of NAV, and 0% to every other ETF.
   The portfolio is long-only and fully invested, with no cash.
6. Hold these weights until the next quarter-end decision.

Implementation notes
* A decision fires only when ctx.is_month_end is True and the month is 3, 6, 9
  or 12. Every other call (other month-ends and the engine's forced initial
  decision, which is not a month-end) returns None. Before the first
  quarter-end the portfolio holds nothing, so "no change" means cash.
* If the window has fewer than 64 rows, the strategy stays in cash ({}).
* An ETF without a valid price on the decision date or 63 sessions earlier is
  left out of the ranking. The five lowest of the rest get 20% each (if fewer
  than five are valid, each valid one still gets 20% and the rest is cash).
* Ties are broken by the ticker's order in the instruments list.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 63
N_LOSERS = 5
WEIGHT = 0.20
QUARTER_MONTHS = (3, 6, 9, 12)


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWC", "EWA", "EWZ", "FXI", "EWY",
        "EWT", "INDA", "EWW", "EWH", "EWL", "EWQ", "EZA",
    ]
    rebalance = "M"
    lookback = FORMATION + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not (ctx.is_month_end and ctx.date.month in QUARTER_MONTHS):
            return None
        if len(prices) < FORMATION + 1:
            return {}

        now = prices.iloc[-1]
        past = prices.iloc[-(FORMATION + 1)]
        ranked = []
        for i, t in enumerate(self.universe):
            p0 = float(past[t])
            p1 = float(now[t])
            if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0.0:
                continue
            ranked.append((p1 / p0 - 1.0, i, t))
        ranked.sort()

        losers = {t for _, _, t in ranked[:N_LOSERS]}
        return {t: (WEIGHT if t in losers else 0.0) for t in self.universe}
