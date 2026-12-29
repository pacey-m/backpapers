"""Country equity index momentum ("Value and Momentum Everywhere", momentum half).

Paper: Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and
Momentum Everywhere", The Journal of Finance 68(3), 929-985. doi:10.1111/jofi.12021

Rules (meta.json "rules"):
1. The universe is one ETF per developed equity market: SPY, EWA, EWO, EWK, EWC,
   EDEN, EWQ, EWG, EWH, EWI, EWJ, EWN, ENOR, EWP, EWD, EWL and EWU.
2. At each month-end t, each ETF's momentum signal is its cumulative return from
   the last close of month t-12 to the last close of month t-1 (adjusted close of
   month t-1 divided by that of month t-12, minus 1), so the most recent month is
   skipped.
3. An ETF is eligible only if it has both of these month-end closes. If fewer
   than 8 ETFs are eligible, hold no positions.
4. Rank the N eligible ETFs by the signal in ascending order (1 = weakest, ties
   get the average rank). Each ETF's raw weight is its rank minus the average
   rank, so stronger markets are long, weaker ones short and the weights sum to
   zero.
5. Scale the raw weights so that the positive weights sum to +1.0 and the
   negative weights sum to -1.0 (one dollar long and one dollar short per dollar
   of NAV). Ineligible ETFs get zero weight. There is no volatility scaling,
   filter or stop.
6. Recompute and rebalance to these weights every month, on the last session of
   the month.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window. The decision date's month is month t; its close is not used in the
  signal.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end. There the month of the decision date is treated as month t.
* Weights are multiplied by 0.999999 so that floating-point rounding cannot push
  gross exposure above the limit of 2.
* If every eligible ETF has the same signal, all raw weights are zero and nothing
  is held.
* lookback = 300 sessions always reaches the last close of month t-12.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
MIN_ELIGIBLE = 8
SHRINK = 0.999999


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWA", "EWO", "EWK", "EWC", "EDEN", "EWQ", "EWG", "EWH",
        "EWI", "EWJ", "EWN", "ENOR", "EWP", "EWD", "EWL", "EWU",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_MONTHS + 1:
            return {}

        recent = month_end.iloc[-(SKIP_MONTHS + 1)]
        past = month_end.iloc[-(FORMATION_MONTHS + 1)]
        signal = (recent / past - 1.0).dropna()
        if len(signal) < MIN_ELIGIBLE:
            return {}

        ranks = signal.rank(method="average", ascending=True)
        raw = ranks - ranks.mean()
        long_sum = float(raw[raw > 0.0].sum())
        short_sum = float(-raw[raw < 0.0].sum())
        if long_sum <= 0.0 or short_sum <= 0.0:
            return {}

        result = {ticker: 0.0 for ticker in self.universe}
        for ticker, value in raw.items():
            side_sum = long_sum if value > 0.0 else short_sum
            result[ticker] = float(value) / side_sum * SHRINK
        return result
