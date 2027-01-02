"""Quarterly country-ETF losers against the basket.

Paper: Veksler, V., Puppala, S. and Pinsky, E. (2026), "Avoid the Winners?
Momentum and Reversal Among Single-Market Equity ETFs", International Journal of
Financial Studies 14, 345. doi:10.3390/ijfs14120345

Rules (meta.json "rules"):
1. Universe: the fifteen country ETFs ARGT, EWA, EWC, EWG, EWJ, EWL, EWP, EWS,
   EWT, EWU, EWW, EWY, EWZ, INDA and MCHI, using daily adjusted closes (total
   returns).
2. Decide only on the last session of each calendar quarter (March, June,
   September, December). On the other month-ends, leave the positions unchanged.
3. Signal: for each ETF, the adjusted close on the current quarter-end divided by
   the adjusted close on the previous quarter-end, minus 1. No day or month is
   skipped.
4. Rank the fifteen ETFs on this return. The five with the lowest returns are the
   Losers. Exact ties are broken by ticker in alphabetical order (our choice).
5. Long leg: 1/5 of NAV in each of the five Losers (100% of NAV in total).
6. Short leg: short 1/15 of NAV in each of all fifteen ETFs (100% of NAV in
   total). Net the two legs per ETF, so each Loser has a weight of +2/15 and each
   of the other ten -1/15 (gross exposure about 133%, net zero).
7. Hold until the next quarter-end, letting weights drift with prices, then rank
   again and reset both legs to the target weights. If there is no position yet
   when the backtest starts, form it from the ranking at the most recent completed
   quarter-end (our choice).

Implementation notes
* A quarter-end close is the last available close in that calendar quarter.
* The current quarter counts as completed only when the decision date is the last
  session of March, June, September or December. With no position on any other
  date (the engine's forced first decision), the ranking uses the two most recent
  completed quarter-ends.
* An ETF lacking a price at either quarter-end (not expected) is left out of the
  ranking and gets weight 0; the short leg is spread equally over the others.
  With fewer than five rankable ETFs nothing is changed.
* lookback = 260 sessions always contains the two most recent completed
  quarter-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

QUARTER_END_MONTHS = (3, 6, 9, 12)
N_LOSERS = 5


class Strategy(BaseStrategy):
    universe = [
        "ARGT", "EWA", "EWC", "EWG", "EWJ", "EWL", "EWP", "EWS",
        "EWT", "EWU", "EWW", "EWY", "EWZ", "INDA", "MCHI",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        is_quarter_end = ctx.is_month_end and ctx.date.month in QUARTER_END_MONTHS
        if not is_quarter_end and ctx.holdings:
            return None

        quarter_closes = prices.groupby(prices.index.to_period("Q")).last()
        if not is_quarter_end:
            # The current quarter is still running: rank on completed quarters only.
            quarter_closes = quarter_closes[quarter_closes.index < ctx.date.to_period("Q")]
        if len(quarter_closes) < 2:
            return None

        returns = (quarter_closes.iloc[-1] / quarter_closes.iloc[-2] - 1.0).dropna()
        ranked = sorted(returns.index, key=lambda t: (float(returns[t]), t))
        if len(ranked) < N_LOSERS:
            return None

        losers = set(ranked[:N_LOSERS])
        short_weight = 1.0 / len(ranked)
        target = {t: 0.0 for t in self.universe}
        for ticker in ranked:
            long_weight = 1.0 / N_LOSERS if ticker in losers else 0.0
            target[ticker] = long_weight - short_weight
        return target
