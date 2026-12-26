"""Same-calendar-month seasonality in S&P 500 stocks.

Paper: Tse, Y. (2017), "Return seasonality in the foreign exchange market",
Applied Economics Letters. doi:10.1080/13504851.2017.1290766

Rules (meta.json "rules"):
1. Decide on the last session of each month. Let M be the calendar month that
   follows the decision month (the month about to be traded).
2. Take each stock's month-end close as its last adjusted daily close in each
   calendar month.
3. For each of the 1 and 2 years before the year of month M, compute the stock's
   return in that same calendar month: month-end close of that month divided by
   the month-end close of the month before it, minus 1. For example, at the end
   of December 2020 use the January 2020 and January 2019 returns.
4. A stock's score is the simple average of the returns available from those two
   years. The one-year-earlier return is required. The two-years-earlier return
   is used when both of its month-end closes exist, otherwise the score is the
   one-year-earlier return alone.
5. Eligible stocks are the S&P 500 members on the decision date that have a
   close on that date and a valid score.
6. Rank the eligible stocks by score. With N eligible stocks, let
   K = floor(N / 10). Buy the K highest-scoring stocks and short the K
   lowest-scoring stocks, breaking ties by ticker in alphabetical order.
7. Each long position has weight +1/K and each short position -1/K, so the
   portfolio is 100% long and 100% short (gross exposure 2, net zero). All other
   stocks have zero weight.
8. If fewer than 100 stocks are eligible, hold no positions.
9. Hold until the next month-end, then rebuild the portfolio from scratch.

Implementation notes
* Months are looked up by calendar label, never by row offset, and a missing
  month-end close is not filled from an earlier month.
* lookback = 507 sessions. The two-years-earlier return needs the month-end
  close 24 months before the decision date, which can be up to 506 rows
  including the decision date. This is slightly more than the price history
  available before 2018, so the engine may start the backtest a few sessions
  late. Early decisions rest on the one-year-earlier return alone.
* The engine's forced initial decision need not be a month-end. M is still the
  calendar month after the month of the decision date.
* Longs are chosen first and removed from the short candidates, so the two legs
  cannot overlap even if many scores are tied.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

YEARS_BACK = (1, 2)
LEG_DIVISOR = 10
MIN_ELIGIBLE = 100


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 507

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        next_month = ctx.date.to_period("M") + 1

        returns: dict[int, pd.Series] = {}
        for years in YEARS_BACK:
            target = next_month - 12 * years
            prior = target - 1
            if target in month_end.index and prior in month_end.index:
                returns[years] = month_end.loc[target] / month_end.loc[prior] - 1.0

        if 1 not in returns:
            return {}

        table = pd.DataFrame(returns)
        score = table.mean(axis=1).where(table[1].notna())

        close = prices.iloc[-1]
        score = score[close.reindex(score.index).notna()]
        score = score[np.isfinite(score)].sort_index()

        count = len(score)
        if count < MIN_ELIGIBLE:
            return {}

        leg = count // LEG_DIVISOR
        # Stable sorts on an alphabetical index break ties by ticker.
        longs = (-score).sort_values(kind="stable").index[:leg]
        shorts = score.drop(longs).sort_values(kind="stable").index[:leg]

        weight = 1.0 / leg
        target_weights = {str(t): weight for t in longs}
        target_weights.update({str(t): -weight for t in shorts})
        return target_weights
