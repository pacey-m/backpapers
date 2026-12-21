"""Weekly serial-correlation rule on securitized real estate ETFs.

Paper: Schindler, F., Rottke, N. B. and Füss, R. (2010), "Testing the
Predictability and Efficiency of Securitized Real Estate Markets", Journal of
Real Estate Portfolio Management. doi:10.1080/10835547.2010.12089867

Rules (meta.json "rules"):
1. Universe: VNQ, VNQI, RWX. Decisions are made on the last NYSE session of
   each week.
2. For each ETF compute r = close at this week's last session / close at the
   previous week's last session - 1.
3. If r > 0, the ETF's target weight is +1/3. If r < 0, it is -1/3. If r == 0,
   the weight is 0.
4. Gross exposure is therefore at most 100% of NAV. Positions are held for the
   following week and re-evaluated at the next weekly decision.
5. The strategy is long or short at all times, so it is rarely out of the
   market, except when an ETF has a zero return.

Implementation notes
* Weekly closes are the last close of each calendar week (Monday to Sunday) in
  the window. The decision date's close is the last row, so it is "this week's
  last session" close; the previous week's close is the last close of the
  preceding calendar week. (The engine's forced first decision is usually not a
  week-end; there the latest close stands in for this week's close.)
* If fewer than two weekly closes are available, or a return is not finite, that
  ETF gets weight 0.
* lookback = 20 sessions always covers at least two calendar weeks.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["VNQ", "VNQI", "RWX"]
    rebalance = "W"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        week_close = prices.groupby(prices.index.to_period("W")).last()
        if len(week_close) < 2:
            return {t: 0.0 for t in self.universe}
        this_week = week_close.iloc[-1]
        prev_week = week_close.iloc[-2]
        out: dict[str, float] = {}
        for t in self.universe:
            cur, prev = float(this_week[t]), float(prev_week[t])
            if not (math.isfinite(cur) and math.isfinite(prev)) or prev <= 0.0:
                out[t] = 0.0
                continue
            r = cur / prev - 1.0
            if r > 0.0:
                out[t] = SLICE
            elif r < 0.0:
                out[t] = -SLICE
            else:
                out[t] = 0.0
        return out
