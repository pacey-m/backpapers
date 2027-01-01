"""Price momentum (12-1) decile long-short portfolio on the S&P 500.

Paper: Khandani, A. E. and Lo, A. W. (2011), "What happened to the quants in
August 2007? Evidence from factors and transactions data", Journal of Financial
Markets 14(1), 1-46. doi:10.1016/j.finmar.2010.07.005

Rules (meta.json "rules"):
1. Rebalance on the last session of each month. The candidates are the S&P 500
   members on that date.
2. For each candidate, compute the price momentum signal as the adjusted close
   at the previous month-end divided by the adjusted close at the month-end
   twelve months before the decision date, minus 1. This is the total return
   over months 2 to 12 back, and the most recent month is skipped. Stocks
   lacking either price, or a price on the decision date, are not ranked.
3. Sort the N ranked stocks by the signal into ten groups. Deciles 1 to 9 each
   hold floor(N/10) stocks and decile 10 holds the rest. Decile 1 has the lowest
   past returns and decile 10 the highest. Ties are broken by ticker name (our
   choice).
4. Go long the decile 10 stocks with a total weight of +1.0 of NAV and short the
   decile 1 stocks with a total weight of -1.0, equally weighted within each
   side. All other stocks have zero weight.
5. Hold the positions without adjustment until the next month-end, when the
   ranking is redone and a new portfolio replaces the old one.

Implementation notes
* A month-end price is the close on the last session of a calendar month. A
  stock with no price on that session is not ranked (nothing is forward-filled).
* The decision date's month is month t, so the signal is P(t-1) / P(t-12) - 1.
  The engine's forced first decision, which is not a month-end, uses the same
  definition.
* Ties are ordered by ascending ticker name, so among equal signals the
  alphabetically earlier ticker goes into the lower decile.
* With fewer than 10 ranked stocks (or fewer than 13 months of history) all
  weights are zero.
* Each side is scaled by (1 - 1e-9) only so that floating-point rounding cannot
  push gross exposure above the cap of 2.
* lookback = 280 sessions always contains the 13 month-ends t-12 to t.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
N_GROUPS = 10
SIDE_WEIGHT = 1.0
ROUNDING_GUARD = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last_of_month = ~prices.index.to_period("M").duplicated(keep="last")
        month_ends = prices.loc[last_of_month]
        if len(month_ends) < FORMATION_MONTHS + 1:
            return {}

        start = month_ends.iloc[-(FORMATION_MONTHS + 1)]
        end = month_ends.iloc[-(SKIP_MONTHS + 1)]
        today = prices.iloc[-1]
        signal = (end / start - 1.0).where(today.notna()).dropna()

        size = len(signal) // N_GROUPS
        if size == 0:
            return {}

        # Sort by ticker first, then stably by signal, so ties follow ticker order.
        ranked = signal.sort_index().sort_values(kind="stable")
        losers = ranked.index[:size]
        winners = ranked.index[(N_GROUPS - 1) * size:]

        long_weight = float(SIDE_WEIGHT / len(winners) * ROUNDING_GUARD)
        short_weight = float(-SIDE_WEIGHT / len(losers) * ROUNDING_GUARD)

        target = {ticker: long_weight for ticker in winners}
        target.update({ticker: short_weight for ticker in losers})
        return target
