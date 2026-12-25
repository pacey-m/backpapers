"""Momentum among expensive stocks (value-momentum interaction).

Paper: Asness, C. S. (1997), "The Interaction of Value and Momentum Strategies",
Financial Analysts Journal 53(2), 29-36. doi:10.2469/faj.v53.n2.2069

Rules (meta.json "rules"):
1. At the last session of each month, take the S&P 500 members on that date that
   have adjusted closes at the decision date t and at 21, 252 and 495 sessions
   before t.
2. Momentum signal: close 21 sessions before t divided by close 252 sessions
   before t, minus 1 (the past year, skipping the latest month).
3. Price-based value proxy: the long-run return, close 252 sessions before t
   divided by close 495 sessions before t, minus 1. A high long-run return marks
   a stock as expensive (low value), a low one as cheap.
4. Sort all eligible stocks independently into quintiles on each of the two
   measures.
5. Expensive group: stocks in the top quintile of long-run return.
6. Long leg: stocks that are in the expensive group and in the top momentum
   quintile, equally weighted, with total weight +0.5.
7. Short leg: stocks that are in the expensive group and in the bottom momentum
   quintile, equally weighted, with total weight -0.5.
8. If either leg has fewer than 5 stocks, hold no positions that month.
9. All other stocks have zero weight and the remaining capital stays in cash.
   Positions are held until the next month-end rebalance.

Implementation notes
* t is the last row of the window, so t-21, t-252 and t-495 are iloc[-22],
  iloc[-253] and iloc[-496]. With fewer than 496 rows there are no positions.
* A stock with a missing close at any of the four dates is not eligible.
* Quintiles come from ranks over the eligible stocks, with columns sorted by
  ticker and rank(method="first"), so ties are broken deterministically. With a
  count not divisible by 5, quintile sizes differ by at most one stock.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end; the same rules are applied to the data up to that date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21
MOMENTUM_START = 252
LONG_RUN_START = 495
QUINTILES = 5
LEG_WEIGHT = 0.5
MIN_LEG_STOCKS = 5


def quintile(signal: pd.Series) -> pd.Series:
    """Quintile of each value: 0 = lowest fifth, 4 = highest fifth."""
    ranks = signal.rank(method="first").astype(int)
    return (ranks - 1) * QUINTILES // len(signal)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = LONG_RUN_START + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) <= LONG_RUN_START:
            return {}

        offsets = [0, SKIP, MOMENTUM_START, LONG_RUN_START]
        points = prices[sorted(prices.columns)].iloc[[-1 - k for k in offsets]]
        points = points.dropna(axis=1)
        if points.shape[1] == 0:
            return {}

        recent = points.iloc[1]
        year_ago = points.iloc[2]
        long_ago = points.iloc[3]
        momentum = recent / year_ago - 1.0
        long_run = year_ago / long_ago - 1.0

        momentum_q = quintile(momentum)
        expensive = quintile(long_run) == QUINTILES - 1
        longs = momentum_q.index[expensive & (momentum_q == QUINTILES - 1)]
        shorts = momentum_q.index[expensive & (momentum_q == 0)]
        if len(longs) < MIN_LEG_STOCKS or len(shorts) < MIN_LEG_STOCKS:
            return {}

        target = {ticker: LEG_WEIGHT / len(longs) for ticker in longs}
        target.update({ticker: -LEG_WEIGHT / len(shorts) for ticker in shorts})
        return target
