"""Individual stock reversal: buy recent losers, short recent winners.

Paper: Brown, R. and Wang, B. (2025), "Winners Revert, Losers Revert—Granularity
Matters", The Journal of Beta Investment Strategies. doi:10.3905/jbis.2025.1.102

Rules (meta.json "rules"):
1. Decide on the last session of each month, using that day's S&P 500 members.
2. For each member, compute its past one-month return: the adjusted close on the
   decision date divided by the adjusted close on the last session of the
   previous calendar month, minus 1. Exclude stocks missing either price.
3. Rank the eligible stocks by this return and let n be one tenth of the number
   of eligible stocks, rounded down (about 50).
4. Buy the n stocks with the lowest returns (recent losers) in equal weights
   totalling +100% of NAV.
5. Short the n stocks with the highest returns (recent winners) in equal weights
   totalling -100% of NAV.
6. All other stocks get zero weight. The portfolio is dollar-neutral with 200%
   gross exposure and is held until the next month-end, when it is rebuilt.

Implementation notes
* The previous month-end close is the last row of the window whose calendar month
  is before the decision date's month. Missing prices are not forward-filled.
* Ties are broken by ticker name (alphabetically first is picked first), and a
  stock already picked as a long cannot also be picked as a short.
* If fewer than 20 stocks are eligible, nothing is held.
* Each side is scaled by 0.999999 so that floating-point rounding cannot push
  gross exposure above 2.
* The engine's one forced initial decision is not a month-end; there the return
  runs from the previous month-end to that date.
* lookback = 30 sessions always reaches back to the previous month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FRACTION_DIVISOR = 10
MIN_ELIGIBLE = 20
SIDE_GROSS = 0.999999


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        earlier = prices.loc[prices.index.to_period("M") < ctx.date.to_period("M")]
        if earlier.empty:
            return {}

        now = prices.iloc[-1]
        before = earlier.iloc[-1]
        returns = (now / before - 1.0).where((now > 0.0) & (before > 0.0)).dropna()
        if len(returns) < MIN_ELIGIBLE:
            return {}

        n = len(returns) // FRACTION_DIVISOR
        by_ticker = returns.sort_index()
        losers = by_ticker.sort_values(kind="stable").index[:n]
        rest = by_ticker.drop(losers)
        winners = (-rest).sort_values(kind="stable").index[:n]

        size = SIDE_GROSS / n
        target = {ticker: size for ticker in losers}
        target.update({ticker: -size for ticker in winners})
        return target
