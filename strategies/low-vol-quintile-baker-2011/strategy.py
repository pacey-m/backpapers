"""Low-volatility quintile of large US stocks, capitalization weighted.

Paper: Baker, M. P., Bradley, B. O. and Wurgler, J. A. (2011), "Benchmarks as Limits
to Arbitrage: Understanding the Low-Volatility Anomaly", Financial Analysts Journal
67(1). doi:10.2469/faj.v67.n1.4

Rules (meta.json "rules"):
1. At the last session of each month, take the S&P 500 members as of that date as the
   universe.
2. For each member, take the adjusted close on the last session of each calendar
   month, including the decision month, and compute simple monthly total returns. Use
   the most recent 60 monthly returns, or all available if there are fewer. A stock
   with fewer than 24 monthly returns is not eligible that month.
3. Each eligible stock's volatility is the sample standard deviation of these monthly
   returns (our choice: sample estimator, raw rather than excess returns). Stocks with
   no market value on the decision date are also left out before ranking (our choice).
4. Rank the eligible stocks from lowest to highest volatility and select the lowest
   fifth by number of stocks (our choice: the number selected is the eligible count
   divided by five, rounded down).
5. Weight the selected stocks in proportion to their market value (shares outstanding
   times price) on the decision date, with weights summing to 100% of NAV. There are no
   short positions and no leverage.
6. Rebalance at every month-end to the new selection and capitalization weights, and
   hold until the next month-end. The portfolio is always fully invested; if no stock
   is eligible, hold cash.

Implementation notes
* expanding = True gives all price history since it begins (2016), so the window holds
  every available monthly return up to 60. lookback = 500 sessions is only what the
  first decision needs, not the length of the volatility window.
* A month-end close is the close on the last row of each calendar month. A monthly
  return is missing if either month-end close is missing (no forward-filling).
* A member must also have a close on the decision date to be eligible.
* The engine's forced initial decision is not a month-end; the latest close stands in
  for it. With prices from 2016 no stock has 24 monthly returns then, so it holds cash.
* Volatility ties are broken by ticker name.
* Market values are ctx.accounts.market_cap as given, which is the whole company for
  each of its share classes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_RETURNS = 60
MIN_RETURNS = 24
QUANTILES = 5


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 500
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_end = prices.loc[~months.duplicated(keep="last")].iloc[-(MAX_RETURNS + 1):]
        returns = (month_end / month_end.shift(1) - 1.0).iloc[1:]

        volatility = returns.std(ddof=1)
        market_cap = ctx.accounts.market_cap.reindex(prices.columns)
        eligible = (
            (returns.count() >= MIN_RETURNS)
            & prices.iloc[-1].notna()
            & np.isfinite(volatility)
            & np.isfinite(market_cap)
            & (market_cap > 0.0)
        )

        ranked = volatility[eligible].sort_index().sort_values(kind="stable")
        selected = ranked.index[: len(ranked) // QUANTILES]
        if len(selected) == 0:
            return {}

        size = market_cap[selected]
        weight = size / size.sum()
        return {ticker: float(value) for ticker, value in weight.items()}
