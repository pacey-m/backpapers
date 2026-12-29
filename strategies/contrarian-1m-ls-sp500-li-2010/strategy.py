"""One-month contrarian winner-loser decile strategy on S&P 500 members.

Paper: Li, B., Qiu, J. and Wu, Y. (2010), "Momentum and seasonality in Chinese
stock markets", Journal of Money, Investment and Banking 17.

Rules (meta.json "rules"):
1. Universe: on the last session of each month, take the stocks that are members
   of the S&P 500 on that date. Keep those with a valid adjusted close both on
   that date and on the last session of the previous month (our choice).
2. Formation return (formation period of one month): for each stock, divide the
   adjusted close on the decision date by the adjusted close on the last session
   of the previous month and subtract 1. No month or day is skipped. Raw returns
   are used, with no market adjustment.
3. Sort the eligible stocks by formation return in ascending order into 10
   deciles. Each extreme decile holds floor(N/10) of the N eligible stocks (our
   choice for the rounding).
4. Contrarian position: buy the bottom decile (past losers) and sell short the
   top decile (past winners).
5. Weight stocks equally within each side. The long side totals +100% of NAV and
   the short side -100% (gross 200%), matching a one-for-one loser-minus-winner
   spread (our choice of scale). All other stocks have zero weight.
6. Hold for one month and rebalance to the new deciles at each month-end. With a
   one-month holding period there are no overlapping portfolios.

Implementation notes
* The columns of ``prices`` are the index members on the decision date.
* The previous month-end is the last row of the window whose calendar month
  precedes that of the decision date. (The engine's one forced initial decision
  is not a month-end; there the latest close stands in for the month-end close.)
* A valid close is one that is present and positive.
* Equal formation returns are ordered by ticker.
* Each side is scaled by 0.999999 so that floating-point rounding cannot push
  gross exposure above the limit of 200%.
* With fewer than 10 eligible stocks, all weights are zero.
* lookback = 30 sessions always reaches the previous month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

DECILES = 10
SIDE_GROSS = 0.999999


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        earlier = prices.loc[months < ctx.date.to_period("M")]
        if earlier.empty:
            return {}

        current = prices.iloc[-1]
        previous = earlier.iloc[-1]
        valid = (current > 0) & (previous > 0)  # NaN compares as False
        formation = current[valid] / previous[valid] - 1.0
        ranked = formation.sort_index().sort_values(kind="stable")

        size = len(ranked) // DECILES
        if size == 0:
            return {}

        weight = SIDE_GROSS / size
        target = {ticker: weight for ticker in ranked.index[:size]}
        target.update({ticker: -weight for ticker in ranked.index[-size:]})
        return target
