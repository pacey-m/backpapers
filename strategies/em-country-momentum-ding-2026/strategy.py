"""Emerging-market country ETF momentum (12-1, long-short).

Paper: Ding, M. (2026), "Post-Publication Decay of Classic Asset-Pricing
Factors: An Updated International Replication through 2026", Zenodo.
doi:10.5281/zenodo.24852975

Rules (meta.json "rules"):
1. Universe: the 15 ETFs EWZ, EWW, EWT, EWY, FXI, EZA, EWM, THD, ECH, TUR,
   EIDO, EPHE, INDA, EPOL, EPU.
2. Rebalance on the last NYSE session of each month.
3. For each ETF, take its adjusted close on the last session of each month. The
   momentum signal is the return from the month-end 12 months before the
   decision month-end to the month-end 1 month before it:
   close(m-1) / close(m-12) - 1. The most recent month is skipped.
4. Rank only ETFs that have valid prices on both of those month-ends. Let N be
   their number; the long and short groups each hold floor(N/3) ETFs (5 when
   all 15 are available).
5. Go long the floor(N/3) ETFs with the highest signal, each weighted
   +1/floor(N/3), so the long side totals +100% of NAV.
6. Go short the floor(N/3) ETFs with the lowest signal, each weighted
   -1/floor(N/3), so the short side totals -100% of NAV.
7. All other ETFs get weight 0. Gross exposure is 2, net exposure is 0, and no
   cash yield is assumed.
8. Hold the weights until the next month-end rebalance.

Implementation notes
* Month-end closes are the actual last session of each calendar month in the
  window (that row's price, NaN included, so a missing price is never replaced
  by an earlier one). The decision date's close is the latest "month-end"
  (index 0 = m); the signal uses rows m-1 and m-12, so 13 month-ends are needed.
  (The engine's forced initial decision is not a month-end; its latest close
  stands in for m, as the extraction notes specify.)
* A price is valid if it is finite and positive. If fewer than 13 month-ends
  are available or fewer than 3 ETFs have a valid signal, all weights are 0.
* Ties in the ranking are broken alphabetically by ticker.
* lookback = 300 sessions (about 14 months) always contains 13 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP_MONTHS = 1
LOOKBACK_MONTHS = 12
GROUPS = 3


class Strategy(BaseStrategy):
    universe = ["EWZ", "EWW", "EWT", "EWY", "FXI", "EZA", "EWM", "THD",
                "ECH", "TUR", "EIDO", "EPHE", "INDA", "EPOL", "EPU"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).tail(1)
        if len(month_end) < LOOKBACK_MONTHS + 1:
            return flat

        recent = month_end.iloc[-1 - SKIP_MONTHS]
        past = month_end.iloc[-1 - LOOKBACK_MONTHS]

        signals: list[tuple[str, float]] = []
        for t in self.universe:
            p1, p12 = float(recent[t]), float(past[t])
            if math.isfinite(p1) and math.isfinite(p12) and p1 > 0.0 and p12 > 0.0:
                signals.append((t, p1 / p12 - 1.0))

        k = len(signals) // GROUPS
        if k == 0:
            return flat

        best = sorted(signals, key=lambda s: (-s[1], s[0]))[:k]
        worst = sorted(signals, key=lambda s: (s[1], s[0]))[:k]
        w = 1.0 / k
        for t, _ in best:
            flat[t] = w
        for t, _ in worst:
            flat[t] = -w
        return flat
