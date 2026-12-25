"""Momentum factor (winners minus losers) on S&P 500 members.

Paper: Santos, J. O. dos, Famá, R. and Mussa, A. (2012), "A adição do fator de
risco momento ao modelo de precificação de ativos dos três fatores de Fama e
French aplicado ao mercado acionário brasileiro", Revista de Gestão.
doi:10.5700/rege473

Rules (meta.json "rules"):
1. Decide on the last session of each month, using the members of the S&P 500
   on that date.
2. Take each stock's month-end adjusted closes (the last close in each calendar
   month). The momentum score is the close at month-end t-1 divided by the close
   at month-end t-12, minus 1, where t is the current month-end. This is an
   11-month return that skips the most recent month.
3. A stock is eligible only if it has a price on the decision date and at both
   month-end t-1 and month-end t-12.
4. Rank the eligible stocks by score. Let n be the number eligible and
   k = floor(0.3 x n). The winners are the k highest scores and the losers are
   the k lowest; break ties by ticker in alphabetical order.
5. Give each winner a weight of +1.0/k and each loser a weight of -1.0/k (100%
   of NAV long, 100% short, gross exposure 2). All other stocks get zero weight.
6. Hold until the next month-end, then rebuild the portfolio from scratch.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window. Months are matched by calendar period and nothing is filled across
  months, so a stock with no price in month t-1 or t-12 is not eligible.
* Ties: one ranking is built (score descending, then ticker A to Z). Winners are
  its first k names and losers its last k, so no stock can be on both sides.
* From the extraction notes: with fewer than 10 eligible stocks, all weights are
  zero.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; there the latest month counts as month t.
* Each side is scaled by a factor a hair below 1 so that floating-point rounding
  cannot push gross exposure above 2.
* lookback = 280 sessions covers the 13 calendar months from t-12 to t.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
TAIL_TENTHS = 3  # winners and losers are each 3/10 of the eligible stocks
MIN_ELIGIBLE = 10
SIDE_GROSS = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        current = ctx.date.to_period("M")
        recent = current - SKIP_MONTHS
        start = current - FORMATION_MONTHS
        if recent not in month_end.index or start not in month_end.index:
            return {}

        score = month_end.loc[recent] / month_end.loc[start] - 1.0
        score = score[prices.iloc[-1].notna()].dropna()

        n = len(score)
        if n < MIN_ELIGIBLE:
            return {}
        k = (TAIL_TENTHS * n) // 10

        ranked = score.sort_index().sort_values(ascending=False, kind="stable")
        weight = SIDE_GROSS / k

        target = {ticker: weight for ticker in ranked.index[:k]}
        target.update({ticker: -weight for ticker in ranked.index[-k:]})
        return target
