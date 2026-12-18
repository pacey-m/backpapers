"""Global REIT trend following and country momentum.

Paper: Moss, A., Clare, A., Thomas, S. and Seaton, J. (2015), "Trend Following
and Momentum Strategies for Global REITs", Journal of Real Estate Portfolio
Management. doi:10.1080/10835547.2015.12089969

Rules (meta.json "rules"):
1. Universe: VNQ, IYR, VNQI, RWX (four REIT ETFs). Decide at each month-end.
2. Trend filter: an ETF passes if its month-end close is above the simple
   average of its last 10 month-end closes (the current one and the nine
   before it).
3. Momentum rank: compute each ETF's total return over the last 12 months of
   month-end closes (close now / close 12 months ago - 1) and rank them.
4. Select the top 2 ETFs by 12-month return, then hold only those that pass
   the trend filter, each with a weight of 50% of NAV.
5. Any slice of an ETF that is not selected or fails the trend filter stays
   in cash (earning nothing).
6. Expected to be fully in cash a modest share of the time (during extended
   REIT downtrends, such as 2020 and 2022).

Implementation notes
* REM is listed in meta.instruments, so it stays in ``universe`` (the validator
  requires universe == instruments), but the rules do not use it: it is never
  ranked and always gets weight 0.
* Month-end closes are the last adjusted close of each calendar month in the
  window; the decision date's close is the latest "month-end" row. (The forced
  initial decision is not a month-end; the latest close stands in for it.)
* 12-month return = latest month-end close / the month-end close 12 rows
  earlier - 1, so 13 month-end rows are needed. lookback = 300 sessions
  (about 14 months) always holds them.
* Ties in the 12-month return are broken alphabetically by ticker. An ETF
  with a missing signal is not ranked.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RANKED = ["VNQ", "IYR", "VNQI", "RWX"]
SMA_MONTHS = 10
MOM_MONTHS = 12
TOP_N = 2
SLICE = 0.50


class Strategy(BaseStrategy):
    universe = ["VNQ", "VNQI", "RWX", "IYR", "REM"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices[RANKED].groupby(prices.index.to_period("M")).last()
        out = {t: 0.0 for t in self.universe}
        if len(month_end) < MOM_MONTHS + 1:
            return out

        close = month_end.iloc[-1]
        sma = month_end.iloc[-SMA_MONTHS:].mean()
        mom = close / month_end.iloc[-(MOM_MONTHS + 1)] - 1.0

        ranked = sorted(
            (t for t in RANKED if pd.notna(mom[t])),
            key=lambda t: (-float(mom[t]), t),
        )
        for t in ranked[:TOP_N]:
            if pd.notna(sma[t]) and float(close[t]) > float(sma[t]):
                out[t] = SLICE
        return out
