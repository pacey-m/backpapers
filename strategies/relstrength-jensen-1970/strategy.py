"""Levy relative strength rule with a cast-out rank, market-hedged.

Paper: Jensen, M. C. and Benington, G. A. (1970), "Random Walks and Technical
Theories: Some Additional Evidence", The Journal of Finance 25(2), 469-482.
doi:10.1111/j.1540-6261.1970.tb00671.x

Rules (meta.json "rules"):
1. Decide on the last session of each week. The stock universe is the S&P 500
   members on that date; SPY is only the hedge and is never ranked.
2. Take weekly closes (the adjusted close on the last session of each week,
   including the decision date). For each member with all of the latest 27 weekly
   closes, compute the relative strength ratio: the current weekly close divided
   by the simple mean of those 27 weekly closes (the current one and the 26
   before it).
3. Rank the eligible members by this ratio from highest (rank 1) to lowest. Let M
   be the number of ranked stocks and N = round(0.10 x M), about 50.
4. Sell every stock currently held whose rank is greater than 0.80 x M (it has
   fallen into the weakest 20%), or that is no longer a member or has no ratio on
   the decision date.
5. Keep all other holdings, however their rank has changed within the top 80%.
6. If fewer than N stocks remain held, add the highest-ranked stocks not already
   held until N are held. On the first decision this means buying the top N. A
   stock is never bought merely because it enters the top 10% while N stocks are
   already held, and holdings are not trimmed if more than N remain.
7. Give every held stock an equal weight of 1 / (number held), so the long side
   totals 100% of NAV. These weights are reset to equal each week.
8. Hold a short position in SPY of -100% of NAV. Gross exposure is 200% and net
   exposure is zero. If no stock can be ranked, hold nothing, including no SPY.

Implementation notes
* A weekly close is the row of the last session of each calendar week in the
  window. A stock with no price on that row has no close for that week. (The
  engine's one forced initial decision may fall mid-week; there the latest close
  stands in for the current weekly close.)
* Ties in the ratio are broken by ticker name. N uses Python's round().
* Current holdings are the non-zero positions in ctx.holdings other than SPY.
* Both sides are multiplied by 1 - 1e-9, only so that floating-point rounding
  cannot push gross exposure above the engine's limit of 2.
* lookback = 150 sessions always contains at least 27 weeks.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
RS_WEEKS = 27
BUY_FRACTION = 0.10
SELL_RANK_FRACTION = 0.80
ROUNDING_GUARD = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "W"
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weeks = prices.index.to_period("W")
        weekly = prices.loc[~weeks.duplicated(keep="last")]
        if len(weekly) < RS_WEEKS:
            return {}

        members = [t for t in prices.columns if t != HEDGE]
        window = weekly[members].iloc[-RS_WEEKS:]
        eligible = window.loc[:, window.notna().all()]
        ratio = (eligible.iloc[-1] / eligible.mean()).dropna()
        ranked = sorted(ratio.index, key=lambda t: (-ratio[t], t))
        count = len(ranked)
        if count == 0:
            return {}
        target = round(BUY_FRACTION * count)

        held = {t for t, w in ctx.holdings.items() if t != HEDGE and w != 0.0}
        # Holdings without a rank (left the index, no ratio) drop out here too.
        longs = [
            t
            for rank, t in enumerate(ranked, start=1)
            if t in held and rank <= SELL_RANK_FRACTION * count
        ]
        vacancies = max(target - len(longs), 0)
        longs += [t for t in ranked if t not in held][:vacancies]
        if not longs:
            return {}

        weight = ROUNDING_GUARD / len(longs)
        out = {t: weight for t in longs}
        out[HEDGE] = -ROUNDING_GUARD
        return out
