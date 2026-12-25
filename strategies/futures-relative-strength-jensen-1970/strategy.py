"""Relative strength across futures markets with a cast-out rank.

Paper: Jensen, M. C. and Benington, G. A. (1970), "Random Walks and Technical
Theories: Some Additional Evidence", The Journal of Finance.
doi:10.1111/j.1540-6261.1970.tb00671.x

Rules (meta.json "rules"):
1. Universe: the 16 futures ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F,
   ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6A=F (front contracts,
   back-adjusted prices).
2. Decide on the last session of each week. A weekly price is the adjusted close
   on the last session of a week.
3. For each market, compute the strength ratio: the current weekly price divided
   by the simple average of the last 27 weekly prices, including the current
   one. A market with fewer than 27 weekly prices is not ranked.
4. Rank the ranked markets by the strength ratio, rank 1 being the highest
   ratio. Break ties by the order of the universe list. Let N be the number of
   ranked markets (normally 16).
5. The entry group size is G = N/4 rounded down (4 when N = 16). The cast-out
   rank is C = 0.75 x N rounded down (12 when N = 16).
6. Long book: keep every market already held long whose rank is C or better.
   Drop the others. Then fill the book up to G positions with the
   highest-ranked markets that are not already held long.
7. Short book: define the reverse rank as N + 1 - rank, so the weakest market
   has reverse rank 1. Keep every market already held short whose reverse rank
   is not above C. Drop the others. Then fill the book up to G positions with
   the markets of lowest reverse rank that are not already held short.
8. On the first decision, when nothing is held, go long the G highest-ranked
   markets and short the G lowest-ranked markets.
9. Weights: each long position is +0.5/G of NAV and each short position is
   -0.5/G. All other markets have zero weight. Held positions are reset to
   these weights at each weekly decision.

Implementation notes
* Weekly prices are the last close of each Monday-to-Sunday week in the window,
  after forward-filling any missing daily close. The decision date's close is
  the current weekly price. (If the engine's forced initial decision falls
  mid-week, the latest close stands in for that week's price.)
* A market is held long or short according to the sign of its position in
  ctx.holdings. A held market that is no longer ranked is dropped.
* A market already in the long book is never used to fill the short book.
* Kept positions are not trimmed if a book holds more than G of them (only
  possible if N falls); each still gets 0.5/G, as rule 9 states.
* If G is 0, nothing is held.
* lookback = 160 sessions always contains at least 27 weeks.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_WEEKS = 27
BOOK_NOTIONAL = 0.5


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F", "LE=F", "HE=F", "6E=F", "6J=F", "6A=F",
    ]
    rebalance = "W"
    lookback = 160

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekly = prices.ffill().groupby(prices.index.to_period("W")).last()
        window = weekly.iloc[-SMA_WEEKS:]
        counts = window.count()
        ratios = window.iloc[-1] / window.mean()

        # Built in universe order; the stable sort keeps that order for ties.
        ranked = [
            t for t in self.universe
            if counts[t] >= SMA_WEEKS and math.isfinite(ratios[t])
        ]
        ranked = sorted(ranked, key=lambda t: -ratios[t])

        target = {t: 0.0 for t in self.universe}
        n = len(ranked)
        group = n // 4
        if group == 0:
            return target
        cast_out = 3 * n // 4
        rank = {t: i + 1 for i, t in enumerate(ranked)}

        longs = [
            t for t in ranked
            if ctx.holdings.get(t, 0.0) > 0.0 and rank[t] <= cast_out
        ]
        for t in ranked:
            if len(longs) >= group:
                break
            if t not in longs:
                longs.append(t)

        shorts = [
            t for t in ranked
            if ctx.holdings.get(t, 0.0) < 0.0 and n + 1 - rank[t] <= cast_out
        ]
        for t in reversed(ranked):
            if len(shorts) >= group:
                break
            if t not in shorts and t not in longs:
                shorts.append(t)

        size = BOOK_NOTIONAL / group
        for t in longs:
            target[t] = size
        for t in shorts:
            target[t] = -size
        return target
