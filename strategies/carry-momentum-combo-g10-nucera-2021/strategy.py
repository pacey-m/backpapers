"""Long-term currency momentum (12-month) in the G10.

Paper: Nucera, F., Sarno, L. and Zinna, G. (2024), "Currency Risk Premia Redux",
Review of Financial Studies. doi:10.1093/rfs/hhad049

Rules (meta.json "rules"):
1. Universe: the nine non-dollar G10 currencies (EUR, GBP, AUD, NZD, JPY, CHF,
   CAD, NOK, SEK), each measured against the US dollar. Decide on the last
   session of each month using month-end closes.
2. Signal: each currency's excess return against the dollar over the past 12
   months, with no month skipped (excess-return form is our choice). It is the
   12-month spot change in dollars per unit of foreign currency (month-end close
   now over the month-end close 12 months earlier, minus 1; for USD_XXX pairs
   invert the price first) plus one year of interest differential, foreign rate
   minus US rate (for USD_XXX pairs flip the sign of the pair's differential).
   The differential is the average of its values at the 12 month-ends starting
   each of those months if the engine supplies that history, otherwise its value
   on the decision date (our choice).
3. Sort the nine currencies from lowest to highest signal into five portfolios,
   P1 to P5. With nine currencies the sizes from P1 to P5 are 2, 2, 1, 2, 2 (our
   choice), so P1 holds the two weakest and P5 the two strongest. Break ties by
   the order of the instrument list (our choice).
4. Go long the P5 currencies, equally weighted to a total of +100% of NAV, and
   short the P1 currencies, equally weighted to a total of -100% of NAV (+50% or
   -50% each). The middle portfolios get zero weight. For USD_XXX pairs, long
   the currency means a negative weight on the pair, and short the currency
   means a positive weight.
5. Hold the positions for one month and re-sort at the next month-end. There are
   no stops, filters or volatility scaling.

Implementation notes
* The engine gives no history of interest differentials, only ``ctx.carry`` on
  the decision date, so that value stands for the year's differential (rule 2).
  ``ctx.carry[pair]`` is r(base) - r(quote), so it is negated for USD_XXX pairs.
* Month-end closes are the last close of each calendar month in the window; 13
  of them are needed. (On the engine's forced initial decision, which need not
  be a month-end, the latest close stands in for the current month-end.)
* The rules do not cover missing data. If any of the nine currencies lacks a
  differential or a month-end price, or there are fewer than 13 month-ends, no
  positions are held.
* Ties: the sort is stable, so tied currencies keep the instrument-list order in
  the lowest-to-highest ranking.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12
SIDE_COUNT = 2          # currencies in P1 and in P5
SIDE_EXPOSURE = 1.0     # total notional on each side, as a fraction of NAV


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
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MOMENTUM_MONTHS + 1:
            return {}
        now = month_end.iloc[-1]
        then = month_end.iloc[-(MOMENTUM_MONTHS + 1)]

        # +1 if the foreign currency is the base of the pair, -1 if the dollar is.
        direction = {t: -1.0 if t.startswith("USD_") else 1.0 for t in self.universe}

        signal: dict[str, float] = {}
        for pair in self.universe:
            if pair not in ctx.carry:
                return {}
            # Raising the price ratio to -1 gives the change in dollars per foreign unit.
            spot_change = float(now[pair] / then[pair]) ** direction[pair] - 1.0
            differential = direction[pair] * float(ctx.carry[pair])
            value = spot_change + differential
            if not math.isfinite(value):
                return {}
            signal[pair] = value

        ranked = sorted(self.universe, key=lambda t: signal[t])
        size = SIDE_EXPOSURE / SIDE_COUNT

        target = {t: 0.0 for t in self.universe}
        for pair in ranked[:SIDE_COUNT]:
            target[pair] = -size * direction[pair]
        for pair in ranked[-SIDE_COUNT:]:
            target[pair] = size * direction[pair]
        return target
