"""International price momentum across country ETFs (long-short).

Paper: Leippold, M. and Lohre, H. (2011), "International price and earnings
momentum", European Journal of Finance. doi:10.1080/1351847x.2011.628683

Rules (meta.json "rules"):
1. At each month-end, compute for every ETF the total return from the close
   7 months earlier to the close 1 month earlier (6-month formation, skipping
   the most recent month), using month-end adjusted closes.
2. Rank ETFs by this return. Take the top quintile (top 4 of 20) as winners and
   the bottom quintile (bottom 4) as losers.
3. Give each winner +1/(2*4) = +12.5% weight and each loser -12.5% weight, so
   gross exposure is 100% and net is 0.
4. Hold until the next month-end, then recompute and rebalance fully.
5. Skip ETFs without enough history at the decision date; use the top and
   bottom 20% of those available (at least 2 each side).

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest "month-end" row. The return runs from the
  month-end row 7 back (iloc[-8]) to the month-end row 1 back (iloc[-2]).
  (The engine's forced initial decision is not a month-end; there the latest
  close stands in for the current month-end, as in the other strategies.)
* An ETF is "available" when both of those month-end closes are priced and
  positive. With n available ETFs, each side holds k = max(2, floor(0.2 * n))
  ETFs, each weighted 1/(2k). If fewer than 2k (i.e. fewer than 4) ETFs are
  available, the portfolio is flat.
* Ties in the ranking are broken by ticker name (alphabetical) for determinism.
* Every ETF not selected gets weight 0, so each month-end is a full rebalance.
* lookback = 260 sessions (about 12 months) always contains at least 8 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_START = 8   # month-end row 7 months before the current one (iloc[-8])
FORMATION_END = 2     # month-end row 1 month before the current one (iloc[-2])
QUANTILE = 0.20
MIN_PER_SIDE = 2


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWQ", "EWI", "EWP", "EWN", "EWL", "EWD", "EWA",
        "EWC", "EWH", "EWS", "EWT", "EWY", "EWZ", "EWW", "EZA", "EWK", "EWO",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_START:
            return out
        start = month_end.iloc[-FORMATION_START]
        end = month_end.iloc[-FORMATION_END]

        scores: list[tuple[float, str]] = []
        for t in self.universe:
            if t not in prices.columns:
                continue
            p0, p1 = float(start[t]), float(end[t])
            if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0.0 or p1 <= 0.0:
                continue
            scores.append((p1 / p0 - 1.0, t))

        n = len(scores)
        k = max(MIN_PER_SIDE, int(math.floor(QUANTILE * n)))
        if n < 2 * k:
            return out

        ranked = sorted(scores, key=lambda x: (-x[0], x[1]))
        w = 1.0 / (2 * k)
        for _, t in ranked[:k]:
            out[t] = w
        for _, t in ranked[-k:]:
            out[t] = -w
        return out
