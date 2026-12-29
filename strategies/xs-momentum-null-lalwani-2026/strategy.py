"""12-1 momentum winners against the equal-weight universe.

Paper: Lalwani, A. (2026), "Beat the Drift, Not Zero: A Catalogue of Null
Results for End-of-Day Trading Signals on the National Stock Exchange of India",
Zenodo (tietiy Working Paper 2026-02). doi:10.5281/zenodo.25542745

Rules (meta.json "rules"):
1. At the last session of each month, take the S&P 500 members on that date. A
   stock is eligible if it has the month-end closes needed for the signal.
2. For each eligible stock, compute 12-minus-1-month momentum: the close at the
   end of the month one month before the decision month-end, divided by the
   close at the end of the month twelve months before it, minus 1. The latest
   month is skipped.
3. Rank the eligible stocks by this signal and select the top fifth as winners
   (our choice; number of winners = eligible count divided by 5, rounded down).
4. Long leg: hold the winners in equal weights totalling +100% of NAV (our
   choice of equal weights).
5. Short leg: short every eligible stock, winners included, in equal weights
   totalling -100% of NAV. This stands for the same-date equal-weight universe
   benchmark. Each stock's target weight is the sum of its long and short
   weights.
6. Rebalance both legs to these targets every month and hold them until the next
   month-end. There are no stops, filters or volatility scaling.

Implementation notes
* A month-end close is a stock's last close in that calendar month. "Twelve
  months before it" is read as twelve months before the decision month-end (the
  standard 12-1 convention): month_end[-2] / month_end[-13] - 1.
* Eligible means both of those closes and a close on the decision date exist.
* Ties in the signal are broken by ticker (alphabetical order).
* With fewer than 5 eligible stocks there are no winners, so nothing is held.
* The engine's forced initial decision before OOS_START is not a month-end; its
  calendar month is treated as the decision month.
* lookback = 280 sessions always reaches the month-end twelve months back.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
WINNER_DIVISOR = 5
LONG_GROSS = 1.0
SHORT_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_MONTHS + 1:
            return {}

        recent = month_end.iloc[-(SKIP_MONTHS + 1)]
        past = month_end.iloc[-(FORMATION_MONTHS + 1)]
        eligible = recent.notna() & past.notna() & prices.iloc[-1].notna()
        momentum = recent[eligible] / past[eligible] - 1.0

        ranked = momentum.sort_index().sort_values(ascending=False, kind="stable")
        n_eligible = len(ranked)
        n_winners = n_eligible // WINNER_DIVISOR
        if n_winners == 0:
            return {}

        short_weight = -SHORT_GROSS / n_eligible
        long_weight = LONG_GROSS / n_winners
        targets = {ticker: float(short_weight) for ticker in ranked.index}
        for ticker in ranked.index[:n_winners]:
            targets[ticker] = float(long_weight + short_weight)
        return targets
