"""Long-term reversal in commodity futures.

Paper: Richards, A. J. (1997), "Winner-Loser Reversals in National Stock Market
Indices: Can They be Explained?", The Journal of Finance 52(5), 2129-2144.
doi:10.2307/2329478
(The paper studies national stock indices; this applies its reversal rule to
commodity futures.)

Rules (meta.json "rules"):
1. Rebalance on the last session of each month. Trade only the front-contract
   futures of the 19 listed commodities, using their back-adjusted daily
   settlement prices.
2. For each market, take the month-end close (the last available close of each
   calendar month) and compute the formation return: the current month-end close
   divided by the month-end close 32 months earlier, minus 1. No month is skipped
   between formation and holding.
3. A market is eligible only if it has both of those month-end closes and a close
   on the decision date. Let N be the number of eligible markets. If N is below
   8, hold no positions.
4. Rank the eligible markets by formation return. Set K = floor(N / 4 + 0.5),
   which is 5 when all 19 markets are eligible.
5. Go long the K markets with the lowest formation returns, each with weight
   +1/K (total +100% of NAV).
6. Go short the K markets with the highest formation returns, each with weight
   -1/K (total -100% of NAV).
7. All other markets get weight 0. Gross notional exposure is 200% of NAV and
   net exposure is zero.
8. The whole portfolio is re-ranked and reset to these weights every month; there
   are no overlapping cohorts, volatility scaling or stop-losses.

Implementation notes
* Month-end closes are the last non-NaN close of each calendar month in the
  window. The earlier one is from the month exactly 32 calendar months before
  the decision date's month. The oldest month in the window may be partial, but
  only its last close is used.
* A market is also excluded if either price is not positive.
* Ties in formation return are ordered by ticker name.
* The engine's one forced initial decision is not a month-end; there the
  decision date's close stands in for the current month-end close.
* lookback = 700 sessions covers the 33 month-end observations.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 32
MIN_MARKETS = 8
FRACTION_DIVISOR = 4


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        current_month = prices.index[-1].to_period("M")
        past_month = current_month - FORMATION_MONTHS
        if past_month not in month_end.index:
            return target

        today = prices.iloc[-1]
        current = month_end.loc[current_month]
        past = month_end.loc[past_month]

        formation: dict[str, float] = {}
        for ticker in self.universe:
            # A NaN fails every "> 0" comparison, so missing prices are excluded.
            if today[ticker] > 0 and current[ticker] > 0 and past[ticker] > 0:
                formation[ticker] = float(current[ticker] / past[ticker] - 1.0)

        count = len(formation)
        if count < MIN_MARKETS:
            return target

        k = math.floor(count / FRACTION_DIVISOR + 0.5)
        ranked = sorted(formation, key=lambda t: (formation[t], t))
        for ticker in ranked[:k]:
            target[ticker] = 1.0 / k
        for ticker in ranked[-k:]:
            target[ticker] = -1.0 / k
        return target
