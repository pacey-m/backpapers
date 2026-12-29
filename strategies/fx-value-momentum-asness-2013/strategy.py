"""Value and momentum everywhere: G10 currency blend.

Paper: Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and
Momentum Everywhere", The Journal of Finance 68(3), 929-985.
doi:10.1111/jofi.12021

Rules (meta.json "rules"):
1. Universe: ten currencies (USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD, NOK, SEK).
   Nine are traded as pairs against the dollar, and the dollar takes part in the
   ranking with signal values of zero.
2. For each non-dollar currency, take its price in US dollars (invert the
   USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK closes) at month-end closes,
   and its annual interest rate minus the US rate on the decision date (reverse
   the sign of the pair's difference for the USD-base pairs). Returns are dollar
   returns including interest.
3. Momentum signal: the return over the past 12 months skipping the most recent
   one, that is P(month-end t-1) / P(month-end t-12) - 1, plus the current rate
   difference times 11/12 as the interest earned. The dollar's signal is 0.
4. Value signal: the negative of the long-run return including interest,
   -(P(month-end t) / P(month-end t-30) - 1 + current rate difference times
   30/12). The dollar's signal is 0.
5. For each signal separately, rank the ten currencies (ascending, ties given
   the average rank). Set each weight proportional to its rank minus the average
   rank, and scale so the positive weights sum to +1 and the negative weights
   to -1.
6. Combine: each currency's weight is 0.5 times its value weight plus 0.5 times
   its momentum weight. No further volatility scaling or rescaling.
7. Trade the nine non-dollar weights: the pair weight equals the currency weight
   for EUR_USD, GBP_USD, AUD_USD and NZD_USD, and minus the currency weight for
   USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK. The dollar's weight is
   implied by these positions and is not traded.
8. Rebalance on the last session of every month.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is month-end t. (On the engine's forced initial
  decision, which is not a month-end, the latest close stands in for it.)
* 31 month-end points (t-30 to t) are needed; lookback = 700 weekdays covers
  about 32 months.
* ctx.carry[pair] is r(base) - r(quote), a yearly fraction, so its sign is
  reversed for the USD-base pairs.
* If there is too little history, or any pair lacks a price or a rate
  difference, all weights are zero.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12
SKIP_MONTHS = 1
VALUE_MONTHS = 30
VALUE_BLEND = 0.5
MOMENTUM_BLEND = 0.5
DOLLAR = "USD"


def _factor_weights(signal: pd.Series) -> pd.Series:
    """Rank weights with the long side summing to +1 and the short side to -1."""
    ranks = signal.rank(method="average", ascending=True)
    centred = ranks - ranks.mean()
    long_side = float(centred[centred > 0.0].sum())
    if long_side <= 0.0:
        return centred * 0.0
    return centred / long_side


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
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < VALUE_MONTHS + 1:
            return flat

        momentum = {DOLLAR: 0.0}
        value = {DOLLAR: 0.0}
        positions: dict[str, tuple[str, float]] = {}  # pair: (currency, sign)
        for pair in self.universe:
            if pair not in ctx.carry:
                return flat
            base, quote = pair.split("_")
            dollar_base = base == DOLLAR
            currency = quote if dollar_base else base
            sign = -1.0 if dollar_base else 1.0

            price = 1.0 / month_end[pair] if dollar_base else month_end[pair]
            rate_diff = sign * float(ctx.carry[pair])
            now = float(price.iloc[-1])
            recent = float(price.iloc[-1 - SKIP_MONTHS])
            year_ago = float(price.iloc[-1 - MOMENTUM_MONTHS])
            long_ago = float(price.iloc[-1 - VALUE_MONTHS])
            if not all(math.isfinite(x) for x in (now, recent, year_ago, long_ago, rate_diff)):
                return flat

            momentum_months = MOMENTUM_MONTHS - SKIP_MONTHS
            momentum[currency] = recent / year_ago - 1.0 + rate_diff * momentum_months / 12.0
            value[currency] = -(now / long_ago - 1.0 + rate_diff * VALUE_MONTHS / 12.0)
            positions[pair] = (currency, sign)

        combined = (
            VALUE_BLEND * _factor_weights(pd.Series(value))
            + MOMENTUM_BLEND * _factor_weights(pd.Series(momentum))
        )
        return {pair: float(sign * combined[currency]) for pair, (currency, sign) in positions.items()}
