"""G10 currency momentum with interest differential.

Paper: Berge, T. J., Jordà, Ò. and Taylor, A. M. (2011), "Currency Carry Trades",
NBER International Seminar on Macroeconomics. doi:10.1086/658309

Rules (meta.json "rules"):
1. Trade nine currencies against the US dollar: AUD, CAD, EUR (in place of
   Germany), JPY, NOK, NZD, SEK, CHF and GBP. Decide on the last session of each
   month.
2. For each currency, express the spot rate as US dollars per unit of foreign
   currency (invert USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK). Compute the
   last month's log change: the log of the rate at this month-end minus the log
   of the rate at the previous month-end.
3. Forecast next month's excess return as 0.114 times that log change, plus the
   one-month interest differential (the foreign annual rate minus the US annual
   rate on the decision date, divided by 12; our choice of conversion). The
   0.114 is the authors' panel estimate for 1986-2008, held fixed (our choice).
   No intercept or country effect is added.
4. Go long the foreign currency against the dollar if the forecast is positive
   and short it if negative; take no position if it is exactly zero or cannot be
   computed (our choice).
5. Give every currency the same absolute weight of 1/9 of NAV, so gross exposure
   is at most 1. Hold until the next month-end, then recompute all positions.

Implementation notes
* Month-end rates are the last close of each calendar month in the window. The
  decision date's close is the last row, so it is the "current month-end". (The
  engine's one forced initial decision, before the backtest starts, may not be a
  month-end; there the latest close stands in for it.)
* Inverting a USD_XXX rate negates its log change. ctx.carry is r(base) -
  r(quote) as an annual fraction, so it is also negated for USD_XXX pairs to give
  the foreign rate minus the US rate.
* A position in the foreign currency is a positive weight on XXX_USD and a
  negative weight on USD_XXX when long (and the reverse when short).
* lookback = 60 weekdays always contains the previous month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_COEF = 0.114
MONTHS_PER_YEAR = 12.0
SLICE = 1.0 / 9.0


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
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        targets = {pair: 0.0 for pair in self.universe}
        if len(month_end) < 2:
            return targets

        for pair in self.universe:
            now = float(month_end[pair].iloc[-1])
            previous = float(month_end[pair].iloc[-2])
            carry = ctx.carry.get(pair)
            if carry is None or not (now > 0.0 and previous > 0.0):
                continue

            # +1 if the pair is quoted as USD per foreign unit, -1 if inverted.
            sign = 1.0 if pair.endswith("_USD") else -1.0
            log_change = sign * (math.log(now) - math.log(previous))
            rate_diff = sign * float(carry) / MONTHS_PER_YEAR
            forecast = MOMENTUM_COEF * log_change + rate_diff
            if not math.isfinite(forecast) or forecast == 0.0:
                continue

            foreign_position = SLICE if forecast > 0.0 else -SLICE
            targets[pair] = sign * foreign_position

        return targets
