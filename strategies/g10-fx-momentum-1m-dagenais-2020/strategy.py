"""G10 one-month currency momentum: three winners against three losers.

Paper: Dagenais, V. (2020), "The Carry Trade and Currency Momentum Strategies:
At the daily frequency with the monthly and daily decision intervals", M.Sc.
thesis, HEC Montreal.
https://reflexion.hec.ca/docs/memoires/dagenais_veronique_m2020.pdf

Rules (meta.json "rules"):
1. Universe: nine currencies, each measured against the US dollar: EUR, GBP,
   AUD, NZD (pairs EUR_USD, GBP_USD, AUD_USD, NZD_USD) and JPY, CHF, CAD, NOK,
   SEK (pairs USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK).
2. Decide on the last session of each month.
3. Signal, for each foreign currency: its log excess return against the dollar
   over the month just ended, ln(V_now / V_prev) + d_prev / 12. V is the dollar
   value of one unit of the foreign currency (the pair's price for XXX_USD, one
   over the price for USD_XXX), V_now is taken on the decision date and V_prev on
   the last session of the previous month. d_prev is the foreign annual interest
   rate minus the US rate on that previous month-end, divided by 12 to stand in
   for the one-month forward discount (our choice).
4. Rank the nine currencies on the signal and split them into three groups of
   three. Go long the three with the highest values and short the three with the
   lowest, equally weighted: +1/3 of NAV in each winner and -1/3 in each loser,
   and zero in the middle three. Each side is 100% of NAV (gross exposure 2).
   For USD_XXX pairs the sign of the pair weight is reversed (long the foreign
   currency means a negative weight on the pair).
5. Hold the positions for one month, until the next month-end, when the signal is
   recomputed and the portfolio is reformed. There is no skipped period, filter,
   stop or volatility scaling.

Implementation notes
* The annual rate difference is divided by 12 once (rule 3 names that division
  both in the formula and in the description of d_prev).
* ctx.carry_history holds r(base) - r(quote) as a yearly fraction. That is
  foreign minus US for XXX_USD and its negative for USD_XXX.
* The previous month-end is the last row of ``prices`` before the decision date's
  calendar month. The rate difference is the last one known on or before it.
* If there is no previous month-end, or any of the nine currencies lacks a price
  or rate, all weights are zero.
* Ties are broken by the order of the instruments list.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

GROUP_SIZE = 3
WEIGHT = 1.0 / GROUP_SIZE
MONTHS_PER_YEAR = 12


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
    lookback = 45

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in self.universe}
        previous = prices.loc[prices.index.to_period("M") < ctx.date.to_period("M")]
        history = ctx.carry_history
        if previous.empty or history is None:
            return flat
        prev_date = previous.index[-1]
        rates = history.loc[history.index <= prev_date]
        if rates.empty:
            return flat
        rate_prev = rates.iloc[-1]
        close_prev = previous.iloc[-1]
        close_now = prices.iloc[-1]

        signals: dict[str, float] = {}
        signs: dict[str, float] = {}
        for pair in self.universe:
            # +1 if the foreign currency is the base of the pair, -1 if the dollar is.
            sign = -1.0 if pair.startswith("USD_") else 1.0
            now = float(close_now[pair])
            prev = float(close_prev[pair])
            rate = float(rate_prev.get(pair, math.nan))
            if not (math.isfinite(now) and math.isfinite(prev) and math.isfinite(rate)):
                return flat
            if now <= 0.0 or prev <= 0.0:
                return flat
            signs[pair] = sign
            signals[pair] = sign * math.log(now / prev) + sign * rate / MONTHS_PER_YEAR

        # sorted() is stable, so ties keep the order of the universe.
        ranked = sorted(self.universe, key=lambda pair: -signals[pair])
        target = dict(flat)
        for pair in ranked[:GROUP_SIZE]:
            target[pair] = signs[pair] * WEIGHT
        for pair in ranked[-GROUP_SIZE:]:
            target[pair] = -signs[pair] * WEIGHT
        return target
