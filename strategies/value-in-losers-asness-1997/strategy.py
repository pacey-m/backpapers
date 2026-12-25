"""Value among momentum losers (S&P 500 long-short).

Paper: Asness, C. S. (1997), "The Interaction of Value and Momentum
Strategies", Financial Analysts Journal 53(2), 29-36. doi:10.2469/faj.v53.n2.2069

Rules (meta.json "rules"):
1. Decide on the last session of each month t, using only the stocks that are
   S&P 500 members on that date. Month-end price P(t-k) is the adjusted close on
   the last session of the month k months before t (P(t) is the decision-date
   close).
2. A stock is eligible if it has a valid adjusted close at all of P(t-23),
   P(t-12), P(t-1) and P(t).
3. Momentum = P(t-1) / P(t-12) - 1 (the past year, skipping the latest month).
4. Value proxy = P(t-12) / P(t-23) - 1 (the return from about two years ago to
   one year ago). A lower return means a cheaper stock; a higher return means a
   more expensive stock.
5. Rank the eligible stocks by momentum and keep the bottom fifth (the losers):
   the floor(N / 5) stocks with the lowest momentum, where N is the number of
   eligible stocks.
6. Within the losers only, rank by the value proxy and let
   n = floor(number of losers / 5). Go long the n stocks with the lowest value
   proxy (cheap) and short the n stocks with the highest value proxy (expensive).
7. Equal-weight each side: each long stock gets +1.0 / n and each short stock
   gets -1.0 / n, so the portfolio is 100% long and 100% short. All other stocks
   get zero weight.
8. Hold until the next month-end, then rebuild the portfolio from scratch.
9. If fewer than 100 stocks are eligible, hold no positions.

Implementation notes
* The members on the decision date are the columns of ``prices``.
* A month-end price is the close on the month's last session row. Missing prices
  are not forward-filled, and a valid close is one that is present and positive.
* If the window holds fewer than 24 month-ends, no positions are held.
* The engine's forced initial decision is not a month-end; there the latest
  close stands in for P(t).
* Ties in either ranking are broken by ticker in alphabetical order. The longs
  and shorts are the two ends of one value ordering, so they never overlap.
* Weights are scaled by 0.999999 so that floating-point rounding cannot push
  gross exposure above 2.
* lookback = 490 sessions reaches back to the month-end 23 months before t.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTH_ENDS_NEEDED = 24
MOMENTUM_MONTHS = 12
SKIP_MONTHS = 1
VALUE_START_MONTHS = 23
FRACTION = 5
MIN_ELIGIBLE = 100
GROSS_SCALE = 0.999999


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 490

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_end = prices.loc[~months.duplicated(keep="last")]
        if len(month_end) < MONTH_ENDS_NEEDED:
            return {}

        # k months before t sits at row -(k + 1); row -1 is the decision date.
        p_now = month_end.iloc[-1]
        p_skip = month_end.iloc[-(SKIP_MONTHS + 1)]
        p_year = month_end.iloc[-(MOMENTUM_MONTHS + 1)]
        p_start = month_end.iloc[-(VALUE_START_MONTHS + 1)]

        valid = (p_now > 0) & (p_skip > 0) & (p_year > 0) & (p_start > 0)
        eligible = sorted(prices.columns[valid.to_numpy()])
        if len(eligible) < MIN_ELIGIBLE:
            return {}

        # Alphabetical order first, then a stable sort, breaks ties by ticker.
        momentum = p_skip[eligible] / p_year[eligible] - 1.0
        ranked_momentum = momentum.sort_values(kind="stable")
        losers = sorted(ranked_momentum.index[: len(eligible) // FRACTION])

        value = p_year[losers] / p_start[losers] - 1.0
        ranked_value = value.sort_values(kind="stable")
        n = len(losers) // FRACTION

        size = GROSS_SCALE / n
        target = {ticker: float(size) for ticker in ranked_value.index[:n]}
        target.update({ticker: float(-size) for ticker in ranked_value.index[-n:]})
        return target
