"""Adaptive asset allocation with market-value-drifting weights.

Paper: Sharpe, W. F. (2010), "Adaptive Asset Allocation Policies",
Financial Analysts Journal 66(3), 45-59. doi:10.2469/faj.v66.n3.3

Rules (meta.json "rules"):
1. Base weights, which proxy the market-value shares of each asset class at the
   start of the window: VTI 0.25, EFA 0.15, EEM 0.08, AGG 0.27, BNDX 0.15,
   VNQ 0.05, TIP 0.05.
2. At each month-end, for each ETF compute growth_i = adjusted close today /
   adjusted close 250 sessions ago. Use 250 sessions, which is about 12 months,
   so that the oldest ETF history required is limited.
3. Raw weight_i = base_weight_i * growth_i. Normalise the raw weights to sum
   to 1. This is the target; all weights are long-only and fully invested.
4. Hold the targets until the next month-end. The portfolio is never
   rebalanced against price moves beyond this monthly update, and cash is 0.

Implementation notes
* "Today" is the decision date's close (the last row of ``prices``); "250
  sessions ago" is the row 250 sessions earlier, ``prices.iloc[-251]``.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the month-end close, as with every other decision.
* Per the extraction notes, if any ETF lacks 250 sessions of history (fewer than
  251 rows, or a missing / non-positive price at either end), the strategy
  returns None and does not trade on that date.
* Between month-ends the holdings drift with prices (engine behaviour), which
  is what rule 4 asks for.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

BASE_WEIGHTS = {
    "VTI": 0.25,
    "EFA": 0.15,
    "EEM": 0.08,
    "AGG": 0.27,
    "BNDX": 0.15,
    "VNQ": 0.05,
    "TIP": 0.05,
}
WINDOW = 250


class Strategy(BaseStrategy):
    universe = ["VTI", "EFA", "EEM", "AGG", "BNDX", "VNQ", "TIP"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW + 1:
            return None
        today = prices.iloc[-1]
        past = prices.iloc[-(WINDOW + 1)]
        raw: dict[str, float] = {}
        for t in self.universe:
            now_px = float(today[t])
            old_px = float(past[t])
            if not (math.isfinite(now_px) and math.isfinite(old_px)) or now_px <= 0.0 or old_px <= 0.0:
                return None
            raw[t] = BASE_WEIGHTS[t] * now_px / old_px
        total = sum(raw.values())
        if not math.isfinite(total) or total <= 0.0:
            return None
        return {t: float(w / total) for t, w in raw.items()}
