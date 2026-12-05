"""Cross-sectional stock momentum on the S&P 500 (6-month formation, 6-month holding).

Paper: Jegadeesh, N. and Titman, S. (1993), "Returns to Buying Winners and Selling
Losers: Implications for Stock Market Efficiency", Journal of Finance 48(1), 65-91.
doi:10.1111/j.1540-6261.1993.tb04702.x

Rules (meta.json "rules"):
1. Universe: the stocks in the S&P 500 on each decision date (point in time,
   including companies later removed or delisted).
2. Decide on the last NYSE session of each month. Formation dates are today and
   the five previous month-ends.
3. At each formation date f, rank the stocks by their return over the 126
   sessions before f (close at f divided by the close 126 sessions earlier,
   minus 1). Only stocks with prices at both points are ranked.
4. Each formation date's portfolio (a "cohort") buys the top decile (winners)
   and sells the bottom decile (losers) in equal weights: n // 10 stocks a side
   (at least 1), n = stocks ranked. Ties are broken by ticker order.
5. The six cohorts each get 1/6 of the book; the book is 50% of NAV long and
   50% short. A stock's weight is the sum over cohorts.
6. Cohorts are ranked among today's members, so a stock that joined the index
   after a cohort's formation can appear in it, and one that left is sold.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 126      # about 6 months of sessions
COHORTS = 6          # one per month, held 6 months
SIDE = 0.5           # NAV long and NAV short


def _formation_rows(index: pd.DatetimeIndex) -> list[int]:
    """Today's row and the last row of each of the previous five calendar months, newest first."""
    month = index.to_period("M")
    rows = [len(index) - 1]
    for i in range(len(index) - 2, -1, -1):
        if month[i] != month[i + 1] and month[i] != month[rows[-1]]:
            rows.append(i)
        if len(rows) == COHORTS:
            break
    return rows


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices.to_numpy(float)
        tickers = list(prices.columns)
        rows = [f for f in _formation_rows(prices.index) if f - FORMATION >= 0]
        if not rows:
            return {}
        out = np.zeros(len(tickers))
        share = SIDE / len(rows)
        for f in rows:
            now, then = px[f], px[f - FORMATION]
            ok = np.isfinite(now) & np.isfinite(then) & (now > 0) & (then > 0)
            if ok.sum() < 2:
                continue
            idx = np.nonzero(ok)[0]
            ret = now[idx] / then[idx] - 1.0
            order = idx[np.lexsort((np.array([tickers[k] for k in idx]), ret))]   # ascending return, ties by ticker
            k = max(1, len(order) // 10)
            out[order[-k:]] += share / k
            out[order[:k]] -= share / k
        return {t: float(x) for t, x in zip(tickers, out) if x != 0.0}
