"""Momentum factor (winners minus losers) from the four-factor model.

Paper: Husodo, Z. A. and Awwaliyah, I. N. (2019), "The Extended Fama-French
Three Factor Model : Revisited", Indonesian Capital Market Review 10(2).
doi:10.21002/icmr.v10i2.11181

Rules (meta.json "rules"):
1. Decide on the last trading session of each month, using the S&P 500 members
   as of that date.
2. For each member, take month-end adjusted closes. The momentum score is the
   close at the previous month-end (t-1) divided by the close twelve month-ends
   before the decision date (t-12), minus 1. This is an 11-month return that
   skips the most recent month.
3. A stock is eligible only if it has a close on the decision date and at every
   month-end from t-12 to t-1.
4. Rank eligible stocks by score. With N eligible stocks, let n be 30% of N
   rounded down.
5. Buy the n highest-scoring stocks in equal weights totalling +100% of NAV.
6. Short the n lowest-scoring stocks in equal weights totalling -100% of NAV.
7. All other stocks get zero weight. Hold the positions until the next
   month-end rebalance.

Implementation notes
* A month-end close is the close on the last session of each calendar month in
  the window. A stock with no price on that session is not eligible (no earlier
  price is substituted).
* The decision date is month-end t. On the engine's one forced initial decision,
  which is not a month-end, the latest close stands in for it.
* Stocks are ranked once, by score (highest first) with ties broken by ticker.
  The winners are the top n and the losers the bottom n, so the legs never
  overlap.
* Each leg is scaled by 0.999999 so floating-point rounding cannot push gross
  exposure above 2.
* The extraction notes suggest holding nothing when fewer than 50 stocks are
  eligible. meta.rules has no such minimum, so none is applied.
* lookback = 300 sessions always contains the 13 month-ends t-12 to t.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
LEG_PERCENT = 30
LEG_GROSS = 0.999999


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_end = prices.loc[~months.duplicated(keep="last")]
        if len(month_end) < FORMATION_MONTHS + 1:
            return {}

        window = month_end.iloc[-(FORMATION_MONTHS + 1):]
        eligible = window.columns[window.notna().all(axis=0)]
        n = len(eligible) * LEG_PERCENT // 100
        if n == 0:
            return {}

        closes = window[sorted(eligible)]
        score = closes.iloc[-2] / closes.iloc[0] - 1.0
        ranked = score.sort_values(ascending=False, kind="stable")

        weight = LEG_GROSS / n
        target = {ticker: weight for ticker in ranked.index[:n]}
        target.update({ticker: -weight for ticker in ranked.index[-n:]})
        return target
