"""Daily G10 carry trade: three high-rate against three low-rate currencies.

Paper: Gunes, D. (2012), "Understanding Carry Trade Risks Using Bayesian
Methods: A Comparison with Other Portfolio Risks from Currency, Commodity and
Stock Markets". doi:10.7916/d87m0fzb

Rules (meta.json "rules"):
1. The ranked currencies are the nine non-dollar G10 currencies: EUR, JPY, GBP,
   CHF, CAD, AUD, NZD, NOK and SEK. The US dollar is the reference currency and
   is not ranked, which keeps the portfolio dollar-neutral (our reading of the
   paper).
2. On each session, measure each currency's short-term interest rate relative to
   the US rate (the paper uses 3-month rates) and rank the nine currencies on
   it. Use the latest value known on the decision date; break exact ties by
   alphabetical order of the currency code (our choice).
3. Buy the three currencies with the highest rates and sell the three with the
   lowest, equally weighted at 1/3 of NAV each (scale is our choice), so 100%
   long, 100% short and zero net. The middle three get zero weight. For pairs
   quoted as USD_XXX, buying currency XXX is a negative weight on the pair and
   selling it is a positive weight.
4. Repeat the ranking and reset the target weights every session (daily
   rebalancing). There is no trend filter, stop or volatility scaling.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). The rate of currency XXX relative to
  the US rate is therefore ctx.carry["XXX_USD"], or -ctx.carry["USD_XXX"].
* The ranking runs from the highest rate difference to the lowest. Among exact
  ties, the code that comes first in the alphabet ranks higher.
* A currency with no rate or no price on the decision date is left out of the
  ranking. With fewer than six currencies left, no position is held.
* The full target weights are returned every session. No price history is used
  beyond the decision date's row, so lookback is 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_SIDE = 3
WEIGHT = 1.0 / N_SIDE
DOLLAR = "USD"


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY",
        "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = prices.iloc[-1]
        # (minus the rate difference, currency code, pair, sign of a long-currency position)
        ranked: list[tuple[float, str, str, float]] = []
        for pair in self.universe:
            rate = ctx.carry.get(pair)
            if rate is None or not math.isfinite(rate) or not math.isfinite(today[pair]):
                continue
            base, quote = pair.split("_")
            code, sign = (base, 1.0) if quote == DOLLAR else (quote, -1.0)
            ranked.append((-sign * float(rate), code, pair, sign))

        if len(ranked) < 2 * N_SIDE:
            return {}

        ranked.sort()
        target = {pair: 0.0 for pair in self.universe}
        for _, _, pair, sign in ranked[:N_SIDE]:
            target[pair] = sign * WEIGHT
        for _, _, pair, sign in ranked[-N_SIDE:]:
            target[pair] = -sign * WEIGHT
        return target
