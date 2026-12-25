"""Levy relative strength across futures markets.

Paper: Levy, R. A. (1967), "Relative Strength as a Criterion for Investment
Selection", The Journal of Finance 22(4), 595-610. doi:10.2307/2326004

Rules (meta.json "rules"):
1. Decide on the last session of each week.
2. For each of the 18 futures, take the back-adjusted closing price on the last
   session of each week for the 27 most recent weeks, including the current one.
3. The relative strength of a market is its current weekly close divided by the
   simple average of those 27 weekly closes.
4. Rank all markets with 27 weekly closes from strongest (rank 1) to weakest
   (rank N, normally 18). Break ties by the order of the instrument list.
5. Long side: keep every market already held long whose rank is 9 or better
   (rank <= N/2, rounded down). Close any other long.
6. Fill empty long slots, up to 3 longs in total, with the highest-ranked
   markets that are not already held long.
7. Short side: keep every market already held short whose rank from the bottom
   (N + 1 - rank) is 9 or better (<= N/2, rounded down). Close any other short.
8. Fill empty short slots, up to 3 shorts in total, with the lowest-ranked
   markets that are not already held short.
9. On the first decision, buy ranks 1 to 3 and short the three lowest ranks.
10. Each long has a weight of +1/6 of NAV and each short -1/6 (50% long and 50%
    short notional, gross exposure 100%). Weights are reset to these values at
    every weekly decision.
11. If fewer than 12 markets have enough history, hold no positions.

Implementation notes
* A weekly close is the last available close in each Monday-to-Sunday calendar
  week of the window. The decision date's close is the current weekly close.
  (The engine's one forced initial decision is not a week-end; there the latest
  close stands in for it.)
* A market with no close on the decision date, or without a close in each of
  the 27 weeks, is not ranked, and any position in it is closed.
* Held longs and shorts are read from the sign of ctx.holdings. With no
  holdings, rules 5-8 reduce to rule 9.
* The full target is returned every week, with 0 for markets not held.
* lookback = 140 sessions always covers the 27 most recent weeks.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEEKS = 27
SLOTS = 3
WEIGHT = 1.0 / 6.0
MIN_MARKETS = 12


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F", "ZC=F",
        "ZS=F", "ZW=F", "LE=F", "HE=F", "6E=F", "6J=F", "6B=F", "6A=F", "6C=F",
    ]
    rebalance = "W"
    lookback = 140

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        weekly = prices.groupby(prices.index.to_period("W")).last().iloc[-WEEKS:]
        count = weekly.count()
        average = weekly.mean()
        close = prices.iloc[-1]

        strength = {
            t: float(close[t] / average[t])
            for t in self.universe
            if count[t] == WEEKS and pd.notna(close[t])
        }
        n = len(strength)
        if n < MIN_MARKETS:
            return target

        # Strongest first; the stable sort keeps instrument-list order on ties.
        ranked = sorted(strength, key=lambda t: -strength[t])
        weakest_first = ranked[::-1]
        band = n // 2

        longs = [t for t in ranked[:band] if ctx.holdings.get(t, 0.0) > 0.0]
        new_longs = [t for t in ranked if ctx.holdings.get(t, 0.0) <= 0.0]
        longs += new_longs[: max(SLOTS - len(longs), 0)]

        shorts = [t for t in weakest_first[:band] if ctx.holdings.get(t, 0.0) < 0.0]
        new_shorts = [t for t in weakest_first if ctx.holdings.get(t, 0.0) >= 0.0]
        shorts += new_shorts[: max(SLOTS - len(shorts), 0)]

        for t in longs:
            target[t] = WEIGHT
        for t in shorts:
            target[t] = -WEIGHT
        return target
