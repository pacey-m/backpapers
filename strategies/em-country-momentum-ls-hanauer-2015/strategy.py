"""Emerging market country ETF momentum, long-short.

Paper: Hanauer, M. X. and Linhart, M. (2015), "Size, Value, and Momentum in
Emerging Market Stock Returns: Integrated or Segmented Pricing?",
Asia-Pacific Journal of Financial Studies. doi:10.1111/ajfs.12086

Rules (meta.json "rules"):
1. Universe: EWZ, EWW, ECH, EZA, TUR, EPOL, EWY, EWT, INDA, FXI, THD, EIDO,
   EWM, EPHE.
2. At each month-end, compute each ETF's momentum as the return from the close
   12 months earlier to the close 1 month earlier (skip the most recent month).
   Use about 252 and 21 sessions back.
3. Rank the ETFs with a valid momentum value. Go long the top 4 with weight
   +1/4 each, which is a total of +1.0.
4. Go short the bottom 4 with weight -1/4 each, which is a total of -1.0.
   Gross exposure is 2.0.
5. Hold until the next month-end, then re-rank. Trades execute at the next
   session's close.

Implementation notes
* Momentum = close[t-21] / close[t-252] - 1, where t is the decision row
  (the last row of ``prices``). This needs 253 rows; lookback = 260.
* An ETF with a missing, zero or non-finite price at either point has no valid
  momentum and is skipped (extraction note). If fewer than 8 ETFs are valid,
  the strategy holds no positions (also from the extraction note); with 8 or
  more, the top 4 and bottom 4 never overlap.
* Ties are broken deterministically by ticker name (alphabetical first wins
  the higher rank for longs and the lower rank for shorts).
* The engine's forced first decision is not a month-end; the same rule is
  applied on that date with its latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_DAYS = 252
SKIP_DAYS = 21
N_SIDE = 4
MIN_VALID = 8
SIDE_WEIGHT = 1.0 / N_SIDE


class Strategy(BaseStrategy):
    universe = ["EWZ", "EWW", "ECH", "EZA", "TUR", "EPOL", "EWY",
                "EWT", "INDA", "FXI", "THD", "EIDO", "EWM", "EPHE"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_DAYS + 1:
            return {}
        recent = prices.iloc[-1 - SKIP_DAYS]
        past = prices.iloc[-1 - LONG_DAYS]

        moms: list[tuple[str, float]] = []
        for t in self.universe:
            if t not in prices.columns:
                continue
            p0 = float(past[t])
            p1 = float(recent[t])
            if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0.0:
                continue
            m = p1 / p0 - 1.0
            if math.isfinite(m):
                moms.append((t, m))

        if len(moms) < MIN_VALID:
            return {}

        longs = sorted(moms, key=lambda x: (-x[1], x[0]))[:N_SIDE]
        shorts = sorted(moms, key=lambda x: (x[1], x[0]))[:N_SIDE]

        out: dict[str, float] = {t: 0.0 for t in self.universe}
        for t, _ in longs:
            out[t] = SIDE_WEIGHT
        for t, _ in shorts:
            out[t] = -SIDE_WEIGHT
        return out
