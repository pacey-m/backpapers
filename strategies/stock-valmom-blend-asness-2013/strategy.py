"""Value and momentum blend in S&P 500 stocks.

Paper: Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and
Momentum Everywhere", The Journal of Finance 68(3), 929-985.
doi:10.1111/jofi.12021

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members as of that date.
   Let P(k) be a stock's adjusted close k sessions before the decision date,
   with P(0) the close on the decision date.
2. A stock is eligible only if P(0), P(21), P(126), P(252) and P(500) all exist
   and are positive.
3. Momentum signal: MOM = P(21) / P(252) - 1, the return over roughly the past
   12 months without the most recent month.
4. Value signal (long-term reversal): VAL = -(P(126) / P(500) - 1), the negative
   of the return from 500 sessions ago to 126 sessions ago, so long-run losers
   count as cheap.
5. Across eligible stocks, convert MOM and VAL separately into ascending
   percentile ranks (higher signal gives a higher rank, ties get the average
   rank). The combined score is 0.5 times the MOM rank plus 0.5 times the VAL
   rank.
6. Let n be the number of eligible stocks divided by 10, rounded down. Sort by
   combined score, breaking ties by ticker in alphabetical order. Buy the n
   highest-scoring stocks and short the n lowest-scoring stocks.
7. Each long stock gets a weight of +1.0/n and each short stock -1.0/n, so the
   portfolio is dollar-neutral with 100% of NAV long and 100% short. All other
   stocks get zero weight.
8. If fewer than 100 stocks are eligible, hold no positions. Positions are held
   until the next month-end rebalance.

Implementation notes
* P(k) is the row k places before the last row of ``prices``. P(500) needs 501
  rows; with fewer, no positions are held. Missing closes are not filled.
* The combined score is computed as the blend of ordinal ranks divided by the
  eligible count. This equals the blend of percentile ranks, and it keeps equal
  scores exactly equal so that the ticker tie-break is not upset by rounding.
* Tie-break (rule 6): one ordering is built, by score from high to low and then
  by ticker from A to Z. The longs are its first n names and the shorts its
  last n.
* The engine's forced initial decision is not a month-end; the same rules are
  applied to it.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21
VALUE_END = 126
MOM_START = 252
VALUE_START = 500
MOM_WEIGHT = 0.5
VALUE_WEIGHT = 0.5
DECILES = 10
MIN_ELIGIBLE = 100


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = VALUE_START + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) <= VALUE_START:
            return {}

        p0 = prices.iloc[-1]
        p21 = prices.iloc[-1 - SKIP]
        p126 = prices.iloc[-1 - VALUE_END]
        p252 = prices.iloc[-1 - MOM_START]
        p500 = prices.iloc[-1 - VALUE_START]

        # NaN compares as False, so this also requires every close to exist.
        eligible = (p0 > 0) & (p21 > 0) & (p126 > 0) & (p252 > 0) & (p500 > 0)
        names = prices.columns[eligible.to_numpy()]
        count = len(names)
        if count < MIN_ELIGIBLE:
            return {}

        momentum = p21[names] / p252[names] - 1.0
        value = -(p126[names] / p500[names] - 1.0)
        score = (
            MOM_WEIGHT * momentum.rank(method="average", ascending=True)
            + VALUE_WEIGHT * value.rank(method="average", ascending=True)
        ) / count

        ordered = score.sort_index().sort_values(ascending=False, kind="stable")
        n = count // DECILES
        size = 1.0 / n

        target = {ticker: size for ticker in ordered.index[:n]}
        target.update({ticker: -size for ticker in ordered.index[-n:]})
        return target
