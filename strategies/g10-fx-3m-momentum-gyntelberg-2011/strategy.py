"""G10 currency momentum on 3-month excess returns.

Paper: Gyntelberg, J. and Schrimpf, A. (2011), "FX strategies in periods of
distress", BIS Quarterly Review, December 2011.
https://econpapers.repec.org/article/bisbisqtr/1112e.htm

Rules (meta.json "rules"):
1. The universe is the nine G10 currencies other than the US dollar (EUR, GBP,
   AUD, NZD, JPY, CHF, CAD, NOK, SEK), each measured against the US dollar.
2. At each month-end, the momentum signal is each currency's excess return
   against the US dollar over the past 3 months: currencies with high values are
   winners and those with low values are losers.
3. Compute the signal as the log change of the currency's dollar value from the
   month-end close three months earlier to the current month-end close, plus
   3/12 of the currency's annual interest rate minus the US rate as observed on
   the decision date (our choice of approximation). For XXX_USD pairs the dollar
   value is the price and the differential is the pair's own; for USD_XXX pairs
   the dollar value is 1/price and the pair's differential has its sign reversed.
4. Rank the nine currencies by the signal. Go long the 25% with the highest
   values and short the 25% with the lowest, which is 2 currencies on each side
   (our choice of rounding 2.25).
5. Weight equally within each side and rebalance at every month-end: +50% of NAV
   in each of the two winner currencies and -50% in each of the two loser
   currencies (100% long, 100% short). For a USD_XXX pair, the pair weight is
   the negative of the currency weight. All other pairs have zero weight.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window. The decision date's close is the last row, so it is the current
  month-end close. (At the engine's one forced initial decision, which is not a
  month-end, the latest close stands in for it.)
* The signal needs four month-end observations (the current one and the one
  three months earlier). Until they exist, no positions are held.
* A currency without both prices or without an interest differential is left
  out. There are still 2 currencies per side if at least 4 remain; otherwise
  nothing is held.
* Ties are broken by the order of the instruments list: in the single ranking
  from highest to lowest signal, the earlier-listed currency ranks higher.
* lookback = 90 weekdays always reaches the month-end three months earlier.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 3
CARRY_FRACTION = MOMENTUM_MONTHS / 12.0
PER_SIDE = 2
SIDE_WEIGHT = 0.50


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
    lookback = 90

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MOMENTUM_MONTHS + 1:
            return flat

        current = month_end.iloc[-1]
        past = month_end.iloc[-(MOMENTUM_MONTHS + 1)]

        signals: dict[str, float] = {}
        for pair in self.universe:
            now_price = float(current[pair])
            past_price = float(past[pair])
            carry = ctx.carry.get(pair)
            if carry is None or not math.isfinite(carry):
                continue
            if not (math.isfinite(now_price) and math.isfinite(past_price)):
                continue
            if now_price <= 0.0 or past_price <= 0.0:
                continue
            # +1 when the currency is the base (XXX_USD), -1 for USD_XXX, where
            # both the price change and the differential reverse sign.
            sign = self._direction(pair)
            spot_change = sign * math.log(now_price / past_price)
            signals[pair] = spot_change + CARRY_FRACTION * sign * float(carry)

        if len(signals) < 2 * PER_SIDE:
            return flat

        # sorted() is stable, so ties keep the order of the universe list.
        ranked = sorted(signals, key=lambda pair: -signals[pair])
        target = dict(flat)
        for pair in ranked[:PER_SIDE]:
            target[pair] = SIDE_WEIGHT * self._direction(pair)
        for pair in ranked[-PER_SIDE:]:
            target[pair] = -SIDE_WEIGHT * self._direction(pair)
        return target

    @staticmethod
    def _direction(pair: str) -> float:
        """Pair weight per unit of weight in the non-dollar currency."""
        return 1.0 if pair.endswith("_USD") else -1.0
