"""Twelve-month lag stock seasonality (long-short deciles) on S&P 500 members.

Paper: Jegadeesh, N. (1990), "Evidence of Predictable Behavior of Security
Returns", The Journal of Finance 45(3), 881-898.
doi:10.1111/j.1540-6261.1990.tb05110.x

Rules (meta.json "rules"):
1. Universe: on each decision date, the S&P 500 members as of that date.
   Rebalance at the last trading session of each month.
2. Take month-end closes as the adjusted close on the last session of each
   calendar month. Call the current decision month-end m, and m-k the month-end
   k months earlier.
3. For each member, the signal is its return during the calendar month one year
   before the month about to be held: close(m-11) / close(m-12) - 1. For
   example, at the end of January 2018 the signal is the stock's return during
   February 2017.
4. A member is eligible only if it has valid closes at m-12, at m-11 and on the
   decision date.
5. Rank eligible stocks by the signal. Let n be the number of eligible stocks
   divided by 10, rounded down. The long leg is the n stocks with the highest
   signal and the short leg is the n stocks with the lowest signal. Ties are
   broken by ticker in alphabetical order.
6. Each long stock gets weight +1.0/n and each short stock gets weight -1.0/n,
   so the long leg is 100% of NAV, the short leg is 100% of NAV and gross
   exposure is 2.
7. All other stocks get zero weight. Positions are held until the next
   month-end rebalance. If fewer than 20 stocks are eligible, hold no positions.

Implementation notes
* A month-end close is the value in the last row of each calendar month in the
  window. A missing value there is not filled from earlier days, so that stock
  is not eligible.
* The decision date is the last row and stands for month-end m. This includes
  the engine's forced first decision, which is not a true month-end.
* With fewer than 13 month-ends in the window, hold nothing.
* Each leg is scaled by 0.999999 so floating-point error cannot push gross
  exposure above 2.
* A stock can only be in one leg: the short leg is chosen from the stocks not
  already in the long leg (this matters only if many signals are tied).
* lookback = 280 sessions always reaches back to the month-end m-12.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTH_ENDS_NEEDED = 13
DECILES = 10
MIN_ELIGIBLE = 20
LEG_GROSS = 0.999999


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_ends = prices[~prices.index.to_period("M").duplicated(keep="last")]
        if len(month_ends) < MONTH_ENDS_NEEDED:
            return {}

        start = month_ends.iloc[-13]  # close(m-12)
        end = month_ends.iloc[-12]    # close(m-11)
        today = prices.iloc[-1]       # close on the decision date

        eligible = (start > 0.0) & (end > 0.0) & (today > 0.0)
        signal = (end[eligible] / start[eligible] - 1.0).sort_index()
        if len(signal) < MIN_ELIGIBLE:
            return {}

        n = len(signal) // DECILES
        # Stable sorts on an alphabetical index break ties by ticker.
        longs = (-signal).sort_values(kind="stable").index[:n]
        shorts = signal.drop(longs).sort_values(kind="stable").index[:n]

        size = LEG_GROSS / n
        target = {ticker: size for ticker in longs}
        target.update({ticker: -size for ticker in shorts})
        return target
