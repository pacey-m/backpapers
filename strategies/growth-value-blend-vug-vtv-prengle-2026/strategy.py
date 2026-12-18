"""Value-leaning growth/value blend (40% VUG / 60% VTV).

Paper: Prengle, S. H. (2026), "Two Halves, One Index: Testing Whether a
Growth/Value Split of the S&P 500 Escapes the Index's Concentration", Zenodo.
doi:10.5281/zenodo.24352063

Rules (meta.json "rules"):
1. Target weights: 40% VUG and 60% VTV, fully invested, no leverage, no shorts.
2. Rebalancing is called monthly, but the strategy only resets weights at the
   last session of December each year (first decision resets to the targets).
3. On all other month-end decisions, return the weights implied by the drifted
   holdings, that is, no trade. If the engine cannot track drift, approximate
   by returning the target weights at each month-end (documented deviation).
4. No signal, no cash; always invested.

Implementation notes
* The engine supports "no change", so drift is tracked exactly: on every
  month-end other than December the strategy returns None and the holdings
  keep drifting with prices. The fallback in rule 3 is not needed.
* A reset happens when t is the last session of December
  (ctx.is_month_end and the month is 12), or when nothing is held yet. An empty
  ctx.holdings identifies the first decision (the engine's forced initial
  decision, which is usually not a month-end).
* No price signal is used; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGETS = {"VUG": 0.40, "VTV": 0.60}
RESET_MONTH = 12


class Strategy(BaseStrategy):
    universe = ["VUG", "VTV"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        first_decision = len(ctx.holdings) == 0
        december_end = ctx.is_month_end and ctx.date.month == RESET_MONTH
        if first_decision or december_end:
            return {t: float(w) for t, w in TARGETS.items()}
        return None
