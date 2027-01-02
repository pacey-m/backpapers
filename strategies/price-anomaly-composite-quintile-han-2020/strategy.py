"""11-month momentum decile spread on S&P 500 members.

Paper: Han, M., Lee, D.-H. and Kang, H.-G. (2020), "Market anomalies in the
Korean stock market", Journal of Derivatives and Quantitative Studies 28(2),
3-50. doi:10.1108/jdqs-03-2020-0004

Rules (meta.json "rules"):
1. Decide on the last session of each month. The universe is the S&P 500 members
   on that date; portfolios are rebuilt every month.
2. For each member, compute the formation return over the past year excluding the
   latest month: the adjusted close at the month-end one month before the
   decision month-end, divided by the adjusted close at the month-end twelve
   months before the decision month-end, minus 1. This covers 11 monthly
   returns. Skip stocks missing either price or a close on the decision date.
3. Sort the eligible stocks by this return into deciles. With N eligible stocks,
   each extreme decile holds floor(N/10) stocks (our choice for rounding).
4. Buy the top decile (highest formation return) and sell short the bottom decile
   (lowest formation return): the high-minus-low spread.
5. Weight stocks equally within each leg (the paper's secondary weighting; its
   main one is by market value): the long leg totals +100% of NAV and the short
   leg -100%, for a gross exposure of 2.
6. Hold for one month, then replace both legs with the new deciles at the next
   month-end. There are no overlapping portfolios, filters, stops or volatility
   scaling.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  price window. The decision date's month counts as month 0, so the formation
  return runs from the month-end 12 months back to the month-end 1 month back.
  (The engine's one forced initial decision, shortly before OOS_START, is not a
  month-end; its month is still treated as month 0.)
* With fewer than 13 month-ends in the window, or fewer than 10 eligible stocks,
  no positions are held.
* Stocks are ranked with a stable sort after ordering by ticker, so ties are
  broken by ticker.
* lookback = 280 sessions (about 13 months) always contains the 13 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP_MONTHS = 1
FORMATION_MONTHS = 12
DECILES = 10
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_MONTHS + 1:
            return {}

        recent = month_end.iloc[-1 - SKIP_MONTHS]
        start = month_end.iloc[-1 - FORMATION_MONTHS]
        formation = recent / start - 1.0

        has_close = prices.iloc[-1].notna()
        eligible = formation[has_close].dropna()
        count = len(eligible) // DECILES
        if count == 0:
            return {}

        ranked = eligible.sort_index().sort_values(kind="stable")
        weight = LEG_GROSS / count
        targets = {ticker: -weight for ticker in ranked.index[:count]}
        targets.update({ticker: weight for ticker in ranked.index[-count:]})
        return targets
