"""January effect: prior-year losers minus winners in S&P 500 stocks.

Paper: Latif, M., Arshad, S., Fatima, M. and Farooq, S. (2012), "Market
Efficiency, Market Anomalies, Causes, Evidences, and Some Behavioral Aspects of
Market Anomalies", Research Journal of Finance and Accounting.

Rules (meta.json "rules"):
1. Decisions are made at month-ends only. Act at the last session of December;
   at every other month-end the target is either hold or flat, as below.
2. At the December month-end, for every S&P 500 member on that date with a full
   price history, compute the total return over the prior 12 months (about 252
   sessions, ending at the December close).
3. Rank the stocks by that return. Go long the bottom 20% (losers) with equal
   weights summing to +0.5 and short the top 20% (winners) with equal weights
   summing to -0.5, so gross exposure is 1.0.
4. The trade executes at the next session's close, as per the engine, and the
   position is held through January.
5. At the January month-end, set all weights to zero. Stay flat in all other
   months (February to November) with zero weights, and cash earns nothing.
6. The strategy is in the market about one month per year.

Implementation notes
* 12-month return = close(t) / close(t-252) - 1, no skip month. lookback = 253
  rows, and "full price history" means a stock has a positive, non-NaN price on
  all 253 rows of the window; other stocks are skipped.
* Quintile size k = floor(20% of eligible stocks), at least 1. Ties in the
  return are broken by ticker (alphabetical) for determinism.
* The engine's forced first decision (two sessions before 2018-01-01) falls in
  December but is not the month-end, so it returns flat weights (rule 1); the
  December 2017 month-end decision that follows builds the January 2018 trade.
* A January decision that is not a month-end (only possible if the engine called
  one) keeps the positions (None). Every other non-December decision is flat.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RET_SESSIONS = 252
QUANTILE = 0.20
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = RET_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month = ctx.date.month
        if month == 1 and not ctx.is_month_end:
            return None
        if not (month == 12 and ctx.is_month_end):
            return {}
        if len(prices) < RET_SESSIONS + 1:
            return {}

        window = prices.iloc[-(RET_SESSIONS + 1):]
        full = window.notna().all() & (window > 0).all()
        eligible = window.loc[:, full]
        if eligible.shape[1] < 2:
            return {}

        ret = eligible.iloc[-1] / eligible.iloc[0] - 1.0
        ret = ret[ret.map(lambda x: math.isfinite(float(x)))]
        n = len(ret)
        k = max(int(math.floor(n * QUANTILE)), 1)
        if 2 * k > n:
            return {}

        ranked = ret.sort_index().sort_values(kind="mergesort")
        losers = list(ranked.index[:k])
        winners = list(ranked.index[-k:])

        out: dict[str, float] = {}
        for t in losers:
            out[str(t)] = LEG_GROSS / k
        for t in winners:
            out[str(t)] = -LEG_GROSS / k
        return out
