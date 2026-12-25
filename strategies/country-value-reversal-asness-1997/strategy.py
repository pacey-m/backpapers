"""Country value from long-term price reversal.

Paper: Asness, C. S., Liew, J. M. and Stevens, R. L. (1997), "Parallels Between
the Cross-Sectional Predictability of Stock and Country Returns", The Journal of
Portfolio Management. doi:10.3905/jpm.1997.409606

Rules (meta.json "rules"):
1. The universe is 18 country ETFs: EWA, EWO, EWK, EWC, EDEN, EWQ, EWG, EWH,
   EWI, EWJ, EWN, ENOR, EWS, EWP, EWD, EWL, EWU and SPY.
2. On the last trading session of each month, take each ETF's month-end adjusted
   closes (the last available close of each calendar month, with the decision
   date's close as the current month-end, t).
3. For each ETF, compute the signal as the close at month-end t-12 divided by
   the close at month-end t-30, minus 1. This is an 18-month return that ignores
   the most recent 12 months.
4. An ETF is eligible only if it has both of those month-end closes and a price
   on the decision date. If fewer than 12 ETFs are eligible, hold nothing.
5. Rank the eligible ETFs by the signal from lowest to highest, breaking ties
   alphabetically by ticker. Let n be one third of the number of eligible ETFs,
   rounded down (6 when all 18 are eligible).
6. Go long the n ETFs with the lowest signal, each at a weight of +1/n, so the
   long side totals 100% of NAV.
7. Go short the n ETFs with the highest signal, each at a weight of -1/n, so the
   short side totals 100% of NAV.
8. All other ETFs get zero weight. Positions are reset to these target weights
   every month and held until the next month-end decision.

Implementation notes
* Month-end closes are the last non-missing close of each calendar month in the
  window. The latest row belongs to month t, so month-end t-12 is the 13th row
  from the end and month-end t-30 is the 31st. (At the engine's forced initial
  decision, which is not a month-end, the latest close stands in for month t.)
* lookback = 660 sessions covers the 31 month-ends needed (about 630 sessions).
  With fewer than 31 month-ends in the window, nothing is held.
* Each weight is shrunk by a factor of 1 - 1e-9 so that floating-point rounding
  cannot push gross exposure above the limit of 2.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP_MONTHS = 12
FORMATION_MONTHS = 30
MIN_ELIGIBLE = 12
SIDE_GROSS = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = [
        "EWA", "EWO", "EWK", "EWC", "EDEN", "EWQ", "EWG", "EWH", "EWI",
        "EWJ", "EWN", "ENOR", "EWS", "EWP", "EWD", "EWL", "EWU", "SPY",
    ]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_MONTHS + 1:
            return {}

        recent = month_end.iloc[-(SKIP_MONTHS + 1)]
        old = month_end.iloc[-(FORMATION_MONTHS + 1)]
        signal = recent / old - 1.0
        today = prices.iloc[-1]

        eligible = signal[signal.notna() & today.notna()]
        if len(eligible) < MIN_ELIGIBLE:
            return {}

        # Alphabetical order first, then a stable sort, so ties break by ticker.
        ranked = eligible.sort_index().sort_values(kind="stable")
        n = len(ranked) // 3
        size = SIDE_GROSS / n

        targets = {ticker: 0.0 for ticker in self.universe}
        for ticker in ranked.index[:n]:
            targets[ticker] = size
        for ticker in ranked.index[-n:]:
            targets[ticker] = -size
        return targets
