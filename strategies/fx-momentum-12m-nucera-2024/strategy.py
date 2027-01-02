"""Twelve-month currency momentum, winners minus losers (G10).

Paper: Nucera, F., Sarno, L. and Zinna, G. (2024), "Currency Risk Premia Redux",
Review of Financial Studies. doi:10.1093/rfs/hhad049

Rules (meta.json "rules"):
1. Universe: the nine foreign currencies EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK
   and SEK, each measured against the US dollar. Every return and position refers
   to being long the foreign currency. For USD_JPY, USD_CHF, USD_CAD, USD_NOK and
   USD_SEK the price is inverted and the sign of the pair's interest-rate
   difference and of the trading weight is flipped.
2. Decide on the last weekday session of each month and hold the resulting
   positions until the next month-end decision.
3. Monthly excess return of a currency: the percentage change in its US-dollar
   price from the previous month-end close to this month-end close, plus one
   twelfth of the annual interest rate difference (foreign minus US) observed at
   the previous month-end (our choice, in place of forward rates).
4. Signal: the cumulative excess return over the latest 12 months, computed by
   compounding the 12 most recent monthly excess returns (compounding is our
   choice). The month just ended is included and no month is skipped. This needs
   13 month-end closes; with fewer, hold cash.
5. Rank the nine currencies by the signal into five portfolios from lowest (P1)
   to highest (P5), with 2, 2, 1, 2 and 2 currencies (the group sizes are our
   choice). P1 is therefore the two weakest currencies and P5 the two strongest.
6. Hold P5 long and P1 short, equal-weighted within each: +50% of NAV in each of
   the two P5 currencies and -50% in each of the two P1 currencies (100% long,
   100% short, gross exposure 2). All other currencies get zero weight.

Implementation notes
* A month-end close is the close of the last session of each calendar month in
  the window. The decision date's close is the latest "month-end". (At the
  engine's one forced initial decision, which need not be a month-end, the latest
  close stands in for it.)
* The rate for each monthly return is the one in ctx.carry_history at the
  month-end that starts the month. carry is r(base) - r(quote), so it is negated
  for USD_XXX pairs.
* A currency lacking a price or rate anywhere in the window is left out of that
  month's sort; two are still held long and two short. With fewer than five
  currencies the portfolio is in cash.
* Equal signals are ordered as in the universe list (EUR, GBP, AUD, NZD, JPY,
  CHF, CAD, NOK, SEK), the earlier one ranking lower.
* lookback = 300 weekdays always contains at least 13 month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_MONTHS = 12
LEG_SIZE = 2
MIN_CURRENCIES = 5
LEG_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY",
        "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.carry_history is None:
            return {}

        last_of_month = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = prices.loc[last_of_month, self.universe].iloc[-(SIGNAL_MONTHS + 1):]
        if len(month_end) < SIGNAL_MONTHS + 1:
            return {}

        # +1 if the foreign currency is the base of the pair, -1 if the dollar is.
        sign = np.array([-1.0 if pair.startswith("USD_") else 1.0 for pair in self.universe])

        # US-dollar price of each foreign currency (1/price for USD_XXX pairs).
        usd_price = month_end.to_numpy(dtype=float) ** sign
        # Foreign minus US annual rate at each month-end.
        rates = ctx.carry_history.reindex(columns=self.universe).reindex(month_end.index, method="ffill")
        rate_diff = rates.to_numpy(dtype=float) * sign

        excess = usd_price[1:] / usd_price[:-1] - 1.0 + rate_diff[:-1] / 12.0
        signal = np.prod(1.0 + excess, axis=0) - 1.0

        valid = [i for i in range(len(self.universe)) if np.isfinite(signal[i])]
        if len(valid) < MIN_CURRENCIES:
            return {}

        ranked = sorted(valid, key=lambda i: signal[i])  # stable: ties keep universe order
        target: dict[str, float] = {}
        for i in ranked[:LEG_SIZE]:
            target[self.universe[i]] = float(-LEG_WEIGHT * sign[i])
        for i in ranked[-LEG_SIZE:]:
            target[self.universe[i]] = float(LEG_WEIGHT * sign[i])
        return target
