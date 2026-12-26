"""G10 currency momentum (3-month winners minus losers).

Paper: Accominotti, O. and Chambers, D. (2016), "If You're So Smart: John Maynard
Keynes and Currency Speculation in the Interwar Years", The Journal of Economic
History. doi:10.1017/s0022050716000589

Rules (meta.json "rules"):
1. The universe is the nine non-USD G10 currencies, each against the dollar:
   EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK and
   USD_SEK.
2. Decide on the last session of each month.
3. For each currency, form its dollar value: the pair's price for EUR_USD,
   GBP_USD, AUD_USD and NZD_USD, and 1 divided by the pair's price for USD_JPY,
   USD_CHF, USD_CAD, USD_NOK and USD_SEK.
4. Take the month-end value of each series (the last available close in each
   calendar month, the decision date being the current month-end). The momentum
   signal is the current month-end value divided by the value three month-ends
   earlier, minus 1. This is a spot return only; interest-rate differences are
   not part of the signal.
5. Rank the nine currencies by the signal. Go long the three highest and short
   the three lowest, each with an absolute exposure of one third of NAV (long
   leg 100%, short leg 100%, gross 200%). The middle three currencies have zero
   weight.
6. Translate a currency position into a pair weight: for pairs quoted with the
   currency as base (EUR_USD, GBP_USD, AUD_USD, NZD_USD) a long currency
   position is a positive weight; for pairs quoted with USD as base (USD_JPY,
   USD_CHF, USD_CAD, USD_NOK, USD_SEK) a long currency position is a negative
   weight and a short currency position is a positive weight.
7. If any of the nine currencies lacks the four month-end values needed for the
   signal, hold no positions. Weights stay unchanged until the next month-end
   decision.

Implementation notes
* "Four month-end values" means the current month-end and each of the three
  before it must be present for every currency.
* Ties in the signal are broken by the listed instrument order (stable sort):
  the pair listed first ranks higher.
* All nine pairs are returned, with zeros for the unselected ones, so old
  positions are closed.
* The engine's one forced initial decision, before OOS_START, is not a
  month-end; there the latest close stands in for the current month-end value.
* lookback = 130 weekdays (about six months) always contains the four month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

USD_QUOTE_PAIRS = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_BASE_PAIRS = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
FORMATION_MONTHS = 3
LEG_SIZE = 3
POSITION = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = USD_QUOTE_PAIRS + USD_BASE_PAIRS
    rebalance = "M"
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in self.universe}

        # Dollar value of each foreign currency, in the listed instrument order.
        values = pd.DataFrame(
            {
                pair: 1.0 / prices[pair] if pair in USD_BASE_PAIRS else prices[pair]
                for pair in self.universe
            }
        )
        month_end = values.groupby(values.index.to_period("M")).last()
        recent = month_end.iloc[-(FORMATION_MONTHS + 1):]
        if len(recent) < FORMATION_MONTHS + 1 or bool(recent.isna().any().any()):
            return flat

        signal = recent.iloc[-1] / recent.iloc[0] - 1.0
        ranked = signal.sort_values(ascending=False, kind="stable").index.tolist()

        target = dict(flat)
        for pair in ranked[:LEG_SIZE]:
            target[pair] = -POSITION if pair in USD_BASE_PAIRS else POSITION
        for pair in ranked[-LEG_SIZE:]:
            target[pair] = POSITION if pair in USD_BASE_PAIRS else -POSITION
        return target
