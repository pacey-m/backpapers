"""G10 short-term currency momentum.

Paper: Nucera, F., Sarno, L. and Zinna, G. (2024), "Currency Risk Premia Redux",
Review of Financial Studies. doi:10.1093/rfs/hhad049

Rules (meta.json "rules"):
1. Universe: the nine G10 currencies other than the dollar, each measured and
   traded against the US dollar. For EUR, GBP, AUD and NZD the foreign
   currency's dollar price is the pair's price (XXX_USD). For JPY, CHF, CAD, NOK
   and SEK it is 1 divided by the USD_XXX price.
2. At each month-end t, compute each foreign currency's past 1-month excess
   return: S(t)/S(t-1) - 1 + d(t-1)/12. S(t) is its dollar price at this
   month-end and S(t-1) its dollar price at the previous month-end. d(t-1) is
   the annual interest rate of the foreign currency minus that of the dollar as
   known at the previous month-end, the start of the return month. For USD_XXX
   pairs, d is the negative of the pair's rate difference. Approximating the
   forward premium with the rate difference divided by 12, and ranking on excess
   rather than spot return, are our choices. If the previous month-end's rate
   difference is not available (for example on the first decision), use the one
   read at this month-end (our choice).
3. Rank the nine currencies on this 1-month return. The paper sorts into five
   portfolios. With nine currencies, the top portfolio is the two highest-ranked
   and the bottom portfolio is the two lowest-ranked (our choice of portfolio
   sizes).
4. Go long the top portfolio and short the bottom one, equal-weighted inside
   each. Each long currency gets +50% of NAV of foreign-currency exposure and
   each short currency -50% (100% long, 100% short, gross 200%). For USD_XXX
   pairs the pair weight has the opposite sign: long the foreign currency means
   a negative weight on USD_XXX. The other five currencies get zero.
5. Hold the positions for one month and re-sort at the next month-end.

Implementation notes
* Rate difference (applies to EVERY decision): ctx.carry only gives the value at
  the decision date, and the contract forbids keeping state between calls. The
  previous month-end's rate difference is therefore never available, and the
  fallback in rule 2 is always used: d is the value read at this month-end.
* S(t-1) is the last close of the previous calendar month. S(t) is the decision
  date's close. The engine's one forced initial decision is not a month-end;
  there the latest close stands in for it.
* A currency has no signal if a price or its rate difference is missing. If
  fewer than 5 currencies have a signal, or the window has no previous month,
  no positions are held.
* Ties are broken by the order of the instruments list.
* lookback = 30 weekdays always reaches back to the previous month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_SIDE = 2
LEG_WEIGHT = 0.50
MIN_CURRENCIES = 5
MONTHS_PER_YEAR = 12.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "GBP_USD",
        "AUD_USD",
        "NZD_USD",
        "USD_JPY",
        "USD_CHF",
        "USD_CAD",
        "USD_NOK",
        "USD_SEK",
    ]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        previous_month = ctx.date.to_period("M") - 1
        previous_rows = prices.loc[prices.index.to_period("M") == previous_month]
        if previous_rows.empty:
            return {}

        now = prices.iloc[-1]
        before = previous_rows.iloc[-1]

        signals: dict[str, float] = {}
        for pair in self.universe:
            price_now = float(now[pair])
            price_before = float(before[pair])
            rate_diff = ctx.carry.get(pair)
            if rate_diff is None or not math.isfinite(rate_diff):
                continue
            if not (math.isfinite(price_now) and math.isfinite(price_before)):
                continue
            if price_now <= 0.0 or price_before <= 0.0:
                continue

            # Express price and rate difference from the foreign currency's side.
            if pair.startswith("USD_"):
                spot_return = (1.0 / price_now) / (1.0 / price_before) - 1.0
                foreign_diff = -float(rate_diff)
            else:
                spot_return = price_now / price_before - 1.0
                foreign_diff = float(rate_diff)
            signals[pair] = spot_return + foreign_diff / MONTHS_PER_YEAR

        if len(signals) < MIN_CURRENCIES:
            return {}

        # Stable sort: equal signals keep the order of the universe.
        ranked = sorted(signals, key=lambda pair: -signals[pair])

        target = {pair: 0.0 for pair in self.universe}
        for pair in ranked[:N_SIDE]:
            target[pair] = -LEG_WEIGHT if pair.startswith("USD_") else LEG_WEIGHT
        for pair in ranked[-N_SIDE:]:
            target[pair] = LEG_WEIGHT if pair.startswith("USD_") else -LEG_WEIGHT
        return target
