"""Country ETF long-run reversal (overconfidence long-short).

Paper: Daniel, K. and Hirshleifer, D. A. (2015), "Overconfident Investors,
Predictable Returns, and Excessive Trading", Journal of Economic Perspectives
29(4), 61-88. doi:10.1257/jep.29.4.61

Rules (meta.json "rules"):
1. Universe: EWJ, EWG, EWU, EWA, EWC, EWQ, EWP, EWI, EWS, EWH.
2. At each month-end, compute each ETF's trailing 24-month return as
   close(t) / close(t-504 sessions) - 1, using adjusted daily closes.
   504 sessions is about 24 months.
3. Skip any ETF with insufficient history on that date.
4. Rank the ETFs by this return. Go long the 3 lowest (losers), each with
   weight +0.30.
5. Go short the 3 highest (winners), each with weight -0.30.
6. All other ETFs get weight 0. Gross exposure is 1.8 and net exposure is 0.
7. Rebalance monthly at the last session of each month.

Implementation notes
* close(t-504 sessions) is the row 504 sessions before the decision date, so
  the window needs 505 rows: lookback = 505.
* An ETF has "insufficient history" if the window is shorter than 505 rows or
  either close is missing or not positive.
* If fewer than 6 ETFs have a valid return, the portfolio holds cash (the
  long and short baskets of 3 would otherwise overlap); this follows the
  extraction-step notes.
* Ties in the return are broken deterministically by ticker name.
* The engine's forced first decision (not a month-end) applies the same rule.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 504
N_SIDE = 3
WEIGHT = 0.30


class Strategy(BaseStrategy):
    universe = ["EWJ", "EWG", "EWU", "EWA", "EWC", "EWQ", "EWP", "EWI", "EWS", "EWH"]
    rebalance = "M"
    lookback = LOOKBACK_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < LOOKBACK_SESSIONS + 1:
            return out

        rets: list[tuple[float, str]] = []
        for t in self.universe:
            if t not in prices.columns:
                continue
            now = float(prices[t].iloc[-1])
            past = float(prices[t].iloc[-(LOOKBACK_SESSIONS + 1)])
            if not (math.isfinite(now) and math.isfinite(past)) or past <= 0.0 or now <= 0.0:
                continue
            rets.append((now / past - 1.0, t))

        if len(rets) < 2 * N_SIDE:
            return out

        ranked = sorted(rets)
        for _, t in ranked[:N_SIDE]:
            out[t] = WEIGHT
        for _, t in ranked[-N_SIDE:]:
            out[t] = -WEIGHT
        return out
