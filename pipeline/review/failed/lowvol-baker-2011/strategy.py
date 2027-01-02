"""Low-volatility quintile of large US stocks, cap-weighted.

Paper: Baker, M. P., Bradley, B. O. and Wurgler, J. A. (2011), "Benchmarks as
Limits to Arbitrage: Understanding the Low-Volatility Anomaly", Financial
Analysts Journal 67(1). doi:10.2469/faj.v67.n1.4

Rules (meta.json "rules"):
1. Universe: on each decision date, the members of the S&P 500 on that date.
   This stands in for the paper's universe of the 1,000 largest US stocks by
   market value.
2. Signal: for each stock, take the adjusted close on the last session of each
   calendar month and compute simple monthly returns. Volatility is the sample
   standard deviation (our choice) of the most recent monthly total returns (our
   choice: not in excess of a risk-free rate), up to 60 of them. The available
   price window limits this to about 33 or fewer.
3. Eligibility: a stock needs at least 24 monthly returns, a price on the
   decision date and a positive market value. Other stocks are left out. If no
   stock is eligible, hold nothing.
4. Sort the eligible stocks by volatility into five groups with equal numbers of
   stocks, and select the lowest-volatility group (the number of eligible stocks
   divided by five, rounded to the nearest integer).
5. Weight the selected stocks in proportion to their market value (shares
   outstanding times price) on the decision date. The weights are positive and
   sum to 100% of NAV. There are no short positions, leverage or weight caps.
6. Rebalance on the last session of every month: recompute the sort and the
   weights, and sell stocks that are no longer in the lowest group.

Implementation notes
* A month-end price is the price on the last row of each calendar month in the
  window. Nothing is forward-filled: a monthly return exists only if both
  month-end prices exist. The engine's forced initial decision is not a
  month-end; there the latest close stands in for the current month's.
* lookback = 700 sessions (about 33 months). 24 monthly returns need 25
  month-end prices, which is more than 500 sessions. Early in the backtest the
  history is shorter, and nothing is held until enough returns exist.
* The group size is int(n / 5 + 0.5). Volatility ties are broken by ticker.
* Market values are used as supplied by the accounts data, including for
  companies with two share classes among the members.
* When nothing is selected, {} is returned, which closes every position.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_MONTHS = 24
MAX_MONTHS = 60
GROUPS = 5


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_end = prices.loc[~months.duplicated(keep="last")]
        returns = (month_end / month_end.shift(1) - 1.0).iloc[-MAX_MONTHS:]

        volatility = returns.std(ddof=1)
        market_cap = ctx.accounts.market_cap.reindex(prices.columns).astype(float)
        eligible = (
            (returns.count() >= MIN_MONTHS)
            & prices.iloc[-1].notna()
            & np.isfinite(volatility)
            & np.isfinite(market_cap)
            & (market_cap > 0.0)
        )

        ranked = volatility[eligible].sort_index().sort_values(kind="stable")
        size = int(len(ranked) / GROUPS + 0.5)
        if size == 0:
            return {}

        selected = market_cap[ranked.index[:size]]
        weights = selected / selected.sum()
        return {ticker: float(weight) for ticker, weight in weights.items()}
