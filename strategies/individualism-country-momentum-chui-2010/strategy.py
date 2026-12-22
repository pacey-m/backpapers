"""Country momentum in high-individualism markets.

Paper: Chui, A. C. W., Titman, S. D. and Wei, K. C. J. (2010), "Individualism
and Momentum around the World", The Journal of Finance 65(1), 361-392.
doi:10.1111/j.1540-6261.2009.01532.x

Rules (meta.json "rules"):
1. Universe: the 11 ETFs listed in instruments (SPY stands for the US).
2. At each month-end, compute each ETF's return from the close 12 months
   earlier to the close 1 month earlier, skipping the most recent month
   (about 252 sessions back to 21 sessions back).
3. Rank the 11 ETFs by this return.
4. Go long the top 3 at weight +1/6 each (total +0.5) and short the bottom 3
   at weight -1/6 each (total -0.5). The other 5 ETFs get weight 0.
5. Hold until the next month-end, then recompute. Gross exposure is 1.0.

Implementation notes
* Following the extraction notes, the 12-1 return uses month-end closes: the
  last close of each calendar month in the window. The decision date's close
  is the latest "month-end" row (index -1); the return runs from the month-end
  12 months earlier (index -13) to the month-end 1 month earlier (index -2).
  At the engine's forced first decision (not a month-end), the latest close
  stands in for the current month-end, so the same rows are used.
* If fewer than 253 sessions or fewer than 13 month-ends are available, or any
  needed price is missing or non-positive, no positions are held.
* Ties are broken by ticker in alphabetical order (sort by return descending,
  then ticker ascending; the bottom 3 are the last 3 of that ordering).
* lookback = 300 sessions (about 14 months), so the month-end 12 months back
  always falls in a fully covered calendar month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_SESSIONS = 253
FORMATION_MONTHS = 12
N_SIDE = 3
LEG_WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["SPY", "EWA", "EWU", "EWC", "EWN", "EWI", "EWK", "EWD", "EWQ", "EWG", "EWL"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if len(prices) < MIN_SESSIONS:
            return flat
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_MONTHS + 1:
            return flat
        start = month_end.iloc[-(FORMATION_MONTHS + 1)]
        end = month_end.iloc[-2]
        if start.isna().any() or end.isna().any() or (start <= 0).any():
            return flat
        ret = end / start - 1.0
        ranked = sorted(self.universe, key=lambda t: (-float(ret[t]), t))
        out = dict(flat)
        for t in ranked[:N_SIDE]:
            out[t] = LEG_WEIGHT
        for t in ranked[-N_SIDE:]:
            out[t] = -LEG_WEIGHT
        return out
