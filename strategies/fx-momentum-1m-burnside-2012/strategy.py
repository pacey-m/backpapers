"""One-month currency momentum against the US dollar.

Paper: Burnside, C., Eichenbaum, M. S. and Rebelo, S. (2012), "Understanding the
profitability of currency-trading strategies", NBER Reporter 2012(3), 10-14.
http://hdl.handle.net/10419/103224

Rules (meta.json "rules"):
1. Trade nine foreign currencies against the US dollar: EUR, GBP, AUD, NZD, JPY,
   CHF, CAD, NOK and SEK. Each currency is treated as a position in the foreign
   currency, so a long position in JPY, CHF, CAD, NOK or SEK means a short
   position in the corresponding USD_xxx pair.
2. Decide once a month, on the last session of the month. For each currency
   compute the return of a long position over the month just ended:
   S_now / S_prev - 1 + (i_foreign - i_usd) / 12. S is the dollar price of one
   unit of foreign currency at the last session of the current and of the
   previous month. The annual interest difference is the one known at the
   previous month-end (our choice).
3. If that one-month return is positive, hold the foreign currency long for the
   next month. If it is negative, hold it short. If it is exactly zero or cannot
   be computed, hold no position in that currency (our choice).
4. Give every currency the same size: 1/9 of NAV, long or short, so gross
   exposure is at most 1 (unit gross exposure is our choice). Reset all positions
   to these weights at each month-end, with no volatility scaling, filter or stop.

Implementation notes
* S is the pair price for xxx_USD pairs and 1 / price for USD_xxx pairs.
* The engine's carry is r(base) - r(quote), so i_foreign - i_usd is the carry for
  xxx_USD pairs and minus the carry for USD_xxx pairs.
* The previous month-end is the last session in the window that belongs to an
  earlier calendar month. The interest difference is read from ctx.carry_history
  on that session.
* S_now is the decision date's price. On the engine's forced initial decision,
  which is not a month-end, the latest price stands in for the month-end price.
* A flat or missing currency's 1/9 is not redistributed to the others.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
    "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
]
SLICE = 1.0 / 9.0
MONTHS_PER_YEAR = 12.0


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {pair: 0.0 for pair in self.universe}

        months = prices.index.to_period("M")
        earlier = prices.index[months < months[-1]]
        if len(earlier) == 0 or ctx.carry_history is None:
            return target
        prev_date = earlier[-1]
        known = ctx.carry_history.loc[:prev_date]
        if len(known) == 0:
            return target
        rates = known.iloc[-1]

        for pair in self.universe:
            now = float(prices[pair].iloc[-1])
            prev = float(prices.at[prev_date, pair])
            rate = float(rates.get(pair, math.nan))
            if not (math.isfinite(now) and math.isfinite(prev) and math.isfinite(rate)):
                continue
            if now <= 0.0 or prev <= 0.0:
                continue

            # Express price and interest difference as a long foreign-currency position.
            usd_base = pair.startswith("USD_")
            side = -1.0 if usd_base else 1.0
            spot_now = 1.0 / now if usd_base else now
            spot_prev = 1.0 / prev if usd_base else prev
            ret = spot_now / spot_prev - 1.0 + side * rate / MONTHS_PER_YEAR

            if ret > 0.0:
                target[pair] = side * SLICE
            elif ret < 0.0:
                target[pair] = -side * SLICE

        return target
