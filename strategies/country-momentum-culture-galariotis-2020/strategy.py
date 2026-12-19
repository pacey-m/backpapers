"""International country momentum (12-1 month), country-ETF long-short.

Paper: Galariotis, E. and Karagiannis, K. (2020), "Cultural dimensions, economic
policy uncertainty, and momentum investing: international evidence", European
Journal of Finance. doi:10.1080/1351847x.2020.1782959

Rules (meta.json "rules"):
1. Universe: the 18 country ETFs listed in instruments.
2. At each month-end, compute each ETF's total return from the close 12 months
   earlier to the close 1 month earlier (skip the most recent month; use the
   sessions closest to 252 and 21 sessions back).
3. Rank the ETFs by this return. The top 6 (one third) are winners and the
   bottom 6 are losers.
4. Target weights: +1/6 for each winner and -1/6 for each loser, which gives
   gross exposure 2 and net exposure 0. All other ETFs get weight 0.
5. Rebalance monthly at the month-end close; trades execute at the next
   session's close. Skip an ETF without a full 252 sessions of history.

Implementation notes
* The extraction notes mention month-end closes, but rule 2 fixes the anchors
  as the sessions 252 and 21 sessions before the decision date. Since decisions
  fall on month-ends, these are the closes about 12 and 1 months earlier. The
  return is close[t-21] / close[t-252] - 1 (adjusted closes, so total return).
* An ETF is skipped if either anchor close is missing (less than 252 sessions of
  history). With n eligible ETFs, k = max(1, n // 3) per side (k = 6 for all 18),
  weights +1/k and -1/k. Fewer than 2 eligible ETFs: hold nothing.
* Ties in the ranking are broken by ticker name, so the result is deterministic.
* The engine's forced first decision (not a month-end) uses the same rule.
* lookback = 300 sessions covers the 253 rows needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LAG = 252   # sessions back for the start of the formation window (~12 months)
SKIP_LAG = 21    # sessions back for the end of the formation window (~1 month)


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWC", "EWA", "EWH", "EWS", "EWQ", "EWI",
        "EWP", "EWL", "EWD", "EWW", "EWZ", "EWY", "EWT", "INDA", "EZA",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_LAG + 1:
            return {}
        start = prices.iloc[-1 - LONG_LAG]
        end = prices.iloc[-1 - SKIP_LAG]

        returns: list[tuple[float, str]] = []
        for t in self.universe:
            if t not in prices.columns:
                continue
            p0, p1 = start[t], end[t]
            if pd.isna(p0) or pd.isna(p1) or p0 <= 0:
                continue
            r = float(p1) / float(p0) - 1.0
            if r == r and abs(r) != float("inf"):
                returns.append((r, t))

        n = len(returns)
        if n < 2:
            return {}
        k = max(1, n // 3)
        ranked = sorted(returns, key=lambda x: (-x[0], x[1]))
        winners = [t for _, t in ranked[:k]]
        losers = [t for _, t in ranked[-k:]]

        w = 1.0 / k
        out = {t: w for t in winners}
        out.update({t: -w for t in losers})
        return out
