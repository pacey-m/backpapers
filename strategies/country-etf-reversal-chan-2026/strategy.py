"""Monthly short-term reversal on country ETFs.

Paper: Chan, J. and Lee, K. (2026), "QuantCortex: Auditing Financial ML
Backtests with Evaluation Contracts and Executable Checks", arXiv:2611.39297.

Rules (meta.json "rules"):
1. Universe: EWA, EWC, EWG, EWH, EWJ, EWL, EWP, EWQ, EWS, EWU. Decisions are
   taken on the last session of each month.
2. For each ETF, compute the simple 5-session return: close on the decision
   date divided by the close 5 sessions earlier, minus 1. An ETF without a
   valid price on both dates is skipped.
3. Keep only ETFs whose 5-session return is strictly negative.
4. Sort the qualifying ETFs from the lowest (most negative) return upward.
   Break ties by ticker symbol in ascending alphabetical order. Select the
   first three, or fewer if fewer than three qualify.
5. Give each selected ETF a target weight of exactly 1/3 of NAV. Do not
   renormalise when fewer than three qualify. All other ETFs get weight 0.
6. The unallocated fraction (0, 1/3, 2/3 or 1 of NAV) stays in cash, which
   earns nothing. The portfolio is long-only and never leveraged.
7. Hold the targets until the next month-end decision, then recompute from
   scratch.

Implementation notes
* The decision date is the last row of ``prices``; "5 sessions earlier" is the
  row 5 positions before it (row -6).
* A price is valid when it is finite and strictly positive.
* Sorting is on the tuple (return, ticker), so equal returns go to the
  alphabetically earlier ticker.
* The full weight vector is returned at every decision (zeros for unselected
  ETFs). With fewer than 6 rows of history, or no qualifying ETF, the portfolio
  is all cash.
* The engine's forced first decision (not a month-end) applies the same rule
  to the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = ["EWA", "EWC", "EWG", "EWH", "EWJ", "EWL", "EWP", "EWQ", "EWS", "EWU"]
RET_WINDOW = 5
MAX_HOLDINGS = 3
SLOT_WEIGHT = 1.0 / 3.0


def _valid(x: float) -> bool:
    return math.isfinite(x) and x > 0.0


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "M"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < RET_WINDOW + 1:
            return out

        candidates: list[tuple[float, str]] = []
        for t in self.universe:
            if t not in prices.columns:
                continue
            now = float(prices[t].iloc[-1])
            then = float(prices[t].iloc[-(RET_WINDOW + 1)])
            if not (_valid(now) and _valid(then)):
                continue
            ret = now / then - 1.0
            if ret < 0.0:
                candidates.append((ret, t))

        for _, t in sorted(candidates)[:MAX_HOLDINGS]:
            out[t] = SLOT_WEIGHT
        return out
