"""Own-volatility shock timing across futures markets.

Paper: Ismailov Dilshod Anvarjonovich (2025), "Integrating Volatility Shocks
Into Financial Management Methodologies: Evidence From US Equity", Journal of
International Economics Research. doi:10.54216/jier.010203

Rules (meta.json "rules"):
1. The universe is eight futures: ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, 6E=F and
   6J=F. Decisions are made on the last session of each month.
2. For each market, compute daily simple returns from adjusted daily closes
   (close divided by the previous available close, minus 1). Do not fill missing
   closes with new observations.
3. A return belongs to the calendar month of its later date, so the first return
   of a month is measured from the last close of the preceding month.
4. For each market, compute the current month's realised volatility as the
   sample standard deviation (ddof = 1) of its daily returns in the calendar
   month that ends on the decision date. Compute the previous month's realised
   volatility the same way for the preceding calendar month. No annualisation is
   needed.
5. If the current month's volatility is less than or equal to the previous
   month's, set that market's weight to +0.125 (long). If it is higher, set the
   weight to -0.125 (short).
6. A market with fewer than 15 daily returns in either of the two months gets
   weight 0. Its share is not redistributed to the other markets.
7. With all eight markets available, gross notional exposure is exactly 1.0 of
   NAV. Net exposure can range from -1.0 to +1.0. Weights are reset each month.

Implementation notes
* Returns are computed market by market on that market's own non-missing closes.
* The current month is the calendar month of the decision date. The engine's one
  forced initial decision is not a month-end; there the month to date stands in
  for the current month.
* lookback = 70 sessions covers both calendar months and the close preceding the
  previous month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.125
MIN_RETURNS = 15


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "CL=F", "GC=F", "HG=F", "ZC=F", "6E=F", "6J=F"]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        current_month = ctx.date.to_period("M")
        previous_month = current_month - 1
        target: dict[str, float] = {}
        for ticker in self.universe:
            returns = prices[ticker].dropna().pct_change().dropna()
            months = returns.index.to_period("M")
            current = returns[months == current_month]
            previous = returns[months == previous_month]
            if len(current) < MIN_RETURNS or len(previous) < MIN_RETURNS:
                target[ticker] = 0.0
                continue
            rose = float(current.std(ddof=1)) > float(previous.std(ddof=1))
            target[ticker] = -SLICE if rose else SLICE
        return target
