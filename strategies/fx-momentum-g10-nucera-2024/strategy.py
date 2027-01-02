"""One-month currency momentum, winners minus losers (G10).

Paper: Nucera, F., Sarno, L. and Zinna, G. (2024), "Currency Risk Premia Redux",
Review of Financial Studies. doi:10.1093/rfs/hhad049

Rules (meta.json "rules"):
1. Universe: the nine G10 currencies against the US dollar (EUR, JPY, GBP, CHF,
   CAD, AUD, NZD, NOK, SEK). Express each as S = US dollars per unit of foreign
   currency: use the price of EUR_USD, GBP_USD, AUD_USD and NZD_USD as it is,
   and 1 / price for USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK.
2. Decide on the last session of each month, using month-end closes only.
3. Signal for each currency: its excess return over the month just ended,
   S(this month-end) / S(previous month-end) - 1 + d / 12, where d is the annual
   interest rate of the foreign currency minus that of the US dollar (as a
   fraction) observed at the previous month-end. For USD_XXX pairs, flip the
   sign of the pair's rate difference so that it is foreign minus US.
4. Rank the nine currencies on this signal, from lowest to highest, as in a sort
   into five portfolios. The bottom portfolio is the two currencies with the
   lowest excess returns and the top portfolio the two with the highest (two per
   corner portfolio is our choice). The other five currencies are not held.
5. Weight equally within each leg and take the top portfolio minus the bottom
   one: +50% of NAV in each of the two winner currencies and -50% in each of the
   two loser currencies (100% long, 100% short). Being long a foreign currency
   means a positive weight in XXX_USD and a negative weight in USD_XXX; being
   short it means the opposite.
6. Hold for one month and re-form the portfolio at the next month-end, resetting
   the weights. There is no filter, stop or volatility scaling.

Implementation notes
* A month-end is the last session of a calendar month in the window.
* The engine's one forced initial decision is not a month-end. There the signal
  of the last completed month is used (its two month-end closes), so that only
  month-end closes enter.
* The rate difference is ctx.carry_history at the previous month-end. It is
  already an annual fraction, r(base) - r(quote).
* Ties are broken by the order EUR, JPY, GBP, CHF, CAD, AUD, NZD, NOK, SEK
  (a stable ascending sort, so the earlier currency ranks lower).
* A currency without both prices and the rate is left out of the ranking, with
  two currencies still held per leg. With fewer than five valid currencies, or
  without two month-ends, nothing is held.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# (pair, side) in tie-break order. Side +1: the foreign currency is the base
# (XXX_USD); side -1: it is the quote (USD_XXX).
PAIRS = [
    ("EUR_USD", 1),
    ("USD_JPY", -1),
    ("GBP_USD", 1),
    ("USD_CHF", -1),
    ("USD_CAD", -1),
    ("AUD_USD", 1),
    ("NZD_USD", 1),
    ("USD_NOK", -1),
    ("USD_SEK", -1),
]
PER_LEG = 2
MIN_VALID = 5
LEG_WEIGHT = 0.5
MONTHS_PER_YEAR = 12.0


class Strategy(BaseStrategy):
    universe = [pair for pair, _ in PAIRS]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_ends = prices.index[~prices.index.to_period("M").duplicated(keep="last")]
        if not ctx.is_month_end:
            month_ends = month_ends[:-1]
        history = ctx.carry_history
        if len(month_ends) < 2 or history is None:
            return {}
        previous, current = month_ends[-2], month_ends[-1]
        known = history.loc[history.index <= previous]
        if known.empty:
            return {}
        rates = known.iloc[-1]

        signals: list[tuple[float, str, int]] = []
        for pair, side in PAIRS:
            start = float(prices.at[previous, pair])
            end = float(prices.at[current, pair])
            difference = float(rates.get(pair, np.nan))
            if not (start > 0.0 and end > 0.0 and math.isfinite(difference)):
                continue
            spot_return = end / start - 1.0 if side > 0 else start / end - 1.0
            foreign_minus_usd = side * difference
            signals.append((spot_return + foreign_minus_usd / MONTHS_PER_YEAR, pair, side))

        if len(signals) < MIN_VALID:
            return {}
        ranked = sorted(signals, key=lambda item: item[0])

        target = {pair: -LEG_WEIGHT * side for _, pair, side in ranked[:PER_LEG]}
        target.update({pair: LEG_WEIGHT * side for _, pair, side in ranked[-PER_LEG:]})
        return target
