"""Corporate bond momentum on credit ETFs (long-short).

Paper: Jostova, G., Nikolova, S., Philipov, A. and Stahel, C. W. (2013),
"Momentum in Corporate Bond Returns", Review of Financial Studies 26(7),
1649-1693. doi:10.1093/rfs/hht022

Rules (meta.json "rules"):
1. Decide at the last session of each month using month-end adjusted closes.
2. For each ETF, compute the cumulative return from the month-end 7 months ago
   to the month-end 1 month ago (6-month formation, skipping the most recent
   month).
3. ETFs without enough history on a date are excluded from that date's
   ranking; if fewer than 6 ETFs are eligible, hold cash.
4. Rank the eligible ETFs by that return. Go long the top 3, each with weight
   +1/6, and short the bottom 3, each with weight -1/6 (gross exposure 1,
   net 0).
5. All other ETFs get weight 0. Rebalance fully each month.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest row (the "current" month-end). The
  formation return is close[month-end -1] / close[month-end -7] - 1, i.e. rows
  -2 and -8 of the month-end series. (The engine's forced first decision is not
  a month-end; there the latest close stands in for the current month-end.)
* An ETF is eligible only if both month-end closes are present and positive.
* Ties are broken by the order of tickers in ``universe`` (stable sort).
* lookback = 220 sessions (about 10.5 months) always contains at least 8
  month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_START = 8   # month-end 7 months ago -> row -8 of month-end closes
FORMATION_END = 2     # month-end 1 month ago -> row -2 of month-end closes
N_SIDE = 3
MIN_ELIGIBLE = 6
LEG_WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["HYG", "JNK", "LQD", "VCIT", "VCSH", "EMB", "BKLN", "IEF", "TLT"]
    rebalance = "M"
    lookback = 220

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_START:
            return out

        start = month_end.iloc[-FORMATION_START]
        end = month_end.iloc[-FORMATION_END]
        scores: list[tuple[str, float]] = []
        for t in self.universe:
            if t not in month_end.columns:
                continue
            p0, p1 = float(start[t]), float(end[t])
            if math.isfinite(p0) and math.isfinite(p1) and p0 > 0.0 and p1 > 0.0:
                scores.append((t, p1 / p0 - 1.0))

        if len(scores) < MIN_ELIGIBLE:
            return out

        # Stable sort: descending return, ties keep universe order.
        ranked = sorted(scores, key=lambda x: -x[1])
        for t, _ in ranked[:N_SIDE]:
            out[t] = LEG_WEIGHT
        for t, _ in ranked[-N_SIDE:]:
            out[t] = -LEG_WEIGHT
        return out
