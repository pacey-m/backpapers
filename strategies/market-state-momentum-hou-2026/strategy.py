"""Price momentum in up markets.

Paper: Hou, K., Loh, R. K., Peng, L. and Xiong, W. (2026), "A Tale of Two
Anomalies: The Implications of Investor Attention for Price and Earnings
Momentum", Management Science. doi:10.1287/mnsc.2025.00836

Rules (meta.json "rules"):
1. At the last session of each month, take the S&P 500 members on that date as
   the stock universe. All trading decisions are monthly and positions are held
   for one month.
2. Classify the market state from SPY adjusted closes (a total-return proxy for
   the market index): compare the current month-end close with the month-end
   close 24 months earlier. A return of zero or more is an UP state; a negative
   return is a DOWN state.
3. For each member, compute the formation return as the adjusted close at the
   previous month-end divided by the adjusted close at the month-end 12 months
   before the current one, minus 1. This skips the most recent month. Members
   without both prices, or without a current close, are left out.
4. In an UP state, sort the eligible members into five equal-count groups by
   formation return. Buy the top group (winners) with equal weights summing to
   +100% of NAV and short the bottom group (losers) with equal weights summing
   to -100%.
5. In a DOWN state, hold no positions (all cash). This is expected to happen in
   only a small minority of months.

Implementation notes
* A month-end close is the close on the last session of each calendar month in
  the window. A stock with no price on that session has no month-end close.
* The decision date's close is the "current month-end close". The engine's one
  forced initial decision is not a month-end; there the latest close stands in
  for it, and months are counted back from the decision date's month.
* lookback = 502 sessions is the most the index price history allows. Reaching
  the month-end 24 months back can take a few sessions more than that. When the
  window starts just after that month-end (its first row is in the following
  month), the first SPY close in the window stands in for it. This also applies
  to the forced initial decision. It is a close a few sessions late, which can
  only change the market state when the 24-month return is close to zero.
* If the window starts later than that, the market state cannot be classified
  and no positions are held.
* Each of the winner and loser groups holds floor(n / 5) of the n eligible
  stocks. Ties in formation return are ordered by ticker name.
* SPY only classifies the market state; it is never ranked or traded.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
STATE_MONTHS = 24
FORMATION_MONTHS = 12
SKIP_MONTHS = 1
GROUPS = 5
SIDE_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 502

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).tail(1)
        month_end = month_end.set_axis(month_end.index.to_period("M"))
        current = month_end.index[-1]
        state_start = current - STATE_MONTHS
        formation_start = current - FORMATION_MONTHS
        formation_end = current - SKIP_MONTHS

        if state_start in month_end.index:
            market_then = month_end.at[state_start, MARKET]
        elif month_end.index[0] == state_start + 1:
            market_then = prices[MARKET].iloc[0]
        else:
            return {}

        market_return = month_end.at[current, MARKET] / market_then - 1.0
        if not np.isfinite(market_return) or market_return < 0.0:
            return {}

        formation = month_end.loc[formation_end] / month_end.loc[formation_start] - 1.0
        formation = formation.where(prices.iloc[-1].notna())
        formation = formation.drop(MARKET).replace([np.inf, -np.inf], np.nan).dropna()

        size = len(formation) // GROUPS
        if size == 0:
            return {}
        ranked = formation.sort_index().sort_values(kind="stable")
        weight = SIDE_GROSS / size
        targets = {ticker: -weight for ticker in ranked.index[:size]}
        targets.update({ticker: weight for ticker in ranked.index[-size:]})
        return targets
