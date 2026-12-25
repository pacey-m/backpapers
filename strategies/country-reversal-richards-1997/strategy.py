"""Long-term winner-loser reversal in national stock markets (country ETFs).

Paper: Richards, A. J. (1997), "Winner-Loser Reversals in National Stock Market
Indices: Can They be Explained?", The Journal of Finance 52(5), 2129-2144.
doi:10.2307/2329478

Rules (meta.json "rules"):
1. Universe: the 16 country ETFs EWA, EWO, EWC, EDEN, EWQ, EWG, EWH, EWI, EWJ,
   EWN, ENOR, EWP, EWD, EWL, EWU and SPY, using adjusted daily closes in US
   dollars.
2. Decide on the last trading session of each month. A month-end price is the
   adjusted close on the last session of a calendar month; the decision date's
   close is the current month-end price.
3. For each ETF, compute the formation return as the current month-end price
   divided by the month-end price 32 months earlier, minus 1. No recent month
   is skipped.
4. An ETF is eligible only if it has both of these prices. If fewer than 12
   ETFs are eligible, set all weights to zero.
5. Rank the eligible ETFs by formation return. Break ties by ticker in
   alphabetical order.
6. Buy the 4 ETFs with the lowest formation returns (losers) at a weight of
   +0.25 each.
7. Short the 4 ETFs with the highest formation returns (winners) at a weight of
   -0.25 each.
8. All other ETFs have zero weight. The portfolio is 100% long and 100% short
   (gross exposure 2, net zero).
9. Re-rank and reset the weights to these targets at every month-end.

Implementation notes
* A month-end price is the last available close of a calendar month in the
  window. The month 32 months earlier is the 33rd month-end counting back, with
  the current one as the first. The window's first month may be partial; its
  last close is still a valid month-end price.
* The engine's one forced initial decision, before the out-of-sample start, is
  not a month-end; there the latest close stands in for the current month-end
  price.
* Eligible ETFs are sorted once, ascending by (formation return, ticker). The
  first 4 are the losers and the last 4 the winners, so the groups never overlap.
* lookback = 700 sessions is enough to reach the month-end 32 months earlier.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 32
MIN_ELIGIBLE = 12
LEG_SIZE = 4
LEG_WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = [
        "EWA", "EWO", "EWC", "EDEN", "EWQ", "EWG", "EWH", "EWI",
        "EWJ", "EWN", "ENOR", "EWP", "EWD", "EWL", "EWU", "SPY",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        months = prices.index.to_period("M")
        month_end = prices.groupby(months).last()
        formation_month = months[-1] - FORMATION_MONTHS
        if formation_month not in month_end.index:
            return target

        current = prices.iloc[-1]
        earlier = month_end.loc[formation_month]

        ranked: list[tuple[float, str]] = []
        for ticker in self.universe:
            now = current[ticker]
            then = earlier[ticker]
            if pd.notna(now) and pd.notna(then) and then > 0.0:
                ranked.append((float(now / then - 1.0), ticker))

        if len(ranked) < MIN_ELIGIBLE:
            return target

        ranked.sort()
        for _, ticker in ranked[:LEG_SIZE]:
            target[ticker] = LEG_WEIGHT
        for _, ticker in ranked[-LEG_SIZE:]:
            target[ticker] = -LEG_WEIGHT
        return target
