"""Segment-wise country ETF momentum (developed vs emerging).

Paper: Karolyi, G. A. and Wu, Y. (2018), "A New Partial-Segmentation Approach
to Modeling International Stock Returns", Journal of Financial and Quantitative
Analysis. doi:10.1017/s0022109017001016

Rules (meta.json "rules"):
1. Two segments: developed (EWJ, EWG, EWU, EWC, EWA, EWQ, EWL, EWP, EWI, EWS,
   EWH, EWD) and emerging (EWZ, EWY, EWT, INDA, EWW, EZA, TUR, THD, EIDO,
   EPOL, ECH).
2. At each month-end, compute each ETF's momentum as the adjusted close return
   from 12 months ago to 1 month ago (skip the latest month). Use month-end
   closes at lags of about 252 and 21 sessions.
3. Within each segment, rank ETFs by momentum. Go long the top 3 and short the
   bottom 3 of that segment. ETFs without enough history for the lookback are
   excluded from the ranking.
4. Weights: each long ETF gets +1/12 (+0.0833) and each short ETF gets -1/12.
   Each segment is then dollar-neutral with long 0.25 and short 0.25, and
   total gross exposure is 1.0.
5. Hold until the next month-end rebalance. Cash earns nothing.

Implementation notes
* Momentum = close 21 sessions before t divided by the close 252 sessions
  before t, minus 1 (the simplest reading of "lags of about 252 and 21
  sessions"). This needs 253 rows; lookback = 260.
* An ETF with a missing, non-positive or non-finite price at either lag has no
  momentum and is excluded from its segment's ranking.
* If a segment has fewer than 6 ranked ETFs, it uses the top/bottom
  floor(n/2) (capped at 3), still at 1/12 each, so gross never exceeds 1.0.
* Ties in momentum are broken deterministically by ticker name.
* The engine's forced initial decision (not a month-end) uses the same rule
  with the latest close as t.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

DEVELOPED = ["EWJ", "EWG", "EWU", "EWC", "EWA", "EWQ", "EWL", "EWP", "EWI", "EWS", "EWH", "EWD"]
EMERGING = ["EWZ", "EWY", "EWT", "INDA", "EWW", "EZA", "TUR", "THD", "EIDO", "EPOL", "ECH"]
LONG_LAG = 252
SKIP_LAG = 21
N_PICK = 3
WEIGHT = 1.0 / 12.0


class Strategy(BaseStrategy):
    universe = DEVELOPED + EMERGING
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < LONG_LAG + 1:
            return out
        start = prices.iloc[-1 - LONG_LAG]
        end = prices.iloc[-1 - SKIP_LAG]

        for segment in (DEVELOPED, EMERGING):
            ranked = []
            for t in segment:
                if t not in prices.columns:
                    continue
                p0, p1 = float(start[t]), float(end[t])
                if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0.0 or p1 <= 0.0:
                    continue
                ranked.append((p1 / p0 - 1.0, t))
            ranked.sort()  # ascending momentum, ties by ticker
            k = min(N_PICK, len(ranked) // 2)
            if k == 0:
                continue
            for _, t in ranked[:k]:
                out[t] = -WEIGHT
            for _, t in ranked[-k:]:
                out[t] = WEIGHT
        return out
