"""Country equity momentum with a trend filter.

Paper: ap Gwilym, O., Clare, A., Seaton, J. and Thomas, S. H. (2010), "Price and
Momentum as Robust Tactical Approaches to Global Equity Investing", The Journal
of Investing 19(3). doi:10.3905/joi.2010.19.3.080

Rules (meta.json "rules"):
1. Universe: the 32 country ETFs listed in instruments.
2. Rebalance at the close of the last session of each month. Take each ETF's
   month-end adjusted close (the last close of each calendar month, including
   the current one).
3. An ETF is eligible only if it has at least 13 month-end closes.
4. Momentum signal: the current month-end close divided by the month-end close
   12 months earlier, minus 1 (no skipped month).
5. Rank the eligible ETFs by the momentum signal, highest first, and take the
   top 8 (the top quarter of 32) as winners. Break ties by ticker in
   alphabetical order.
6. Trend filter: for each winner, compute the simple average of its last 10
   month-end closes, including the current one. The winner passes if its current
   month-end close is strictly above that average.
7. Give each winner that passes a weight of 1/8 (12.5%). The slice of a winner
   that fails the filter stays in cash; it is not redistributed to other ETFs.
8. All other ETFs have zero weight. No short positions and no leverage.
9. The portfolio is partly or fully in cash when winning markets are in
   downtrends, mainly during broad global bear markets; it is expected to be
   fully invested in most rising markets.

Implementation notes
* An ETF is eligible when none of its last 13 month-end values is missing.
* If fewer than 8 ETFs are eligible, all eligible ones are candidates and each
  still gets at most 1/8.
* The decision date's close is the "current month-end close". The engine's one
  forced initial decision is not a month-end; there the latest close stands in.
* Rule 9 describes the expected behaviour that follows from rules 6 and 7; it
  adds no condition of its own.
* The engine executes the trade at the next session's close. Cash earns nothing.
* lookback = 290 sessions always contains at least 13 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12
SMA_MONTHS = 10
TOP_N = 8
SLICE = 1.0 / TOP_N


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWC", "EWW", "EWZ", "ECH", "EWU", "EWG", "EWQ",
        "EWI", "EWP", "EWN", "EWK", "EWL", "EWD", "EWO", "ENOR",
        "EDEN", "EFNL", "EWJ", "EWA", "ENZL", "EWH", "EWS", "EWY",
        "EWT", "MCHI", "INDA", "EWM", "THD", "EIDO", "EZA", "TUR",
    ]
    rebalance = "M"
    lookback = 290

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MOMENTUM_MONTHS + 1:
            return target

        recent = month_end.iloc[-(MOMENTUM_MONTHS + 1):]
        eligible = [t for t in self.universe if bool(recent[t].notna().all())]

        momentum = {
            t: float(recent[t].iloc[-1] / recent[t].iloc[0] - 1.0) for t in eligible
        }
        winners = sorted(eligible, key=lambda t: (-momentum[t], t))[:TOP_N]

        for t in winners:
            current = float(recent[t].iloc[-1])
            average = float(recent[t].iloc[-SMA_MONTHS:].mean())
            if current > average:
                target[t] = SLICE
        return target
