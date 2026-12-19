"""G10 currency carry high-minus-low (Lustig-Verdelhan style portfolios).

Paper: Burnside, C. (2011), "The Cross Section of Foreign Currency Risk Premia
and Consumption Growth Risk: Comment", American Economic Review 101(7),
3456-3476. doi:10.1257/aer.101.7.3456

Rules (meta.json "rules"):
1. Universe: the nine USD pairs listed. For each currency X other than USD,
   define its rate differential versus USD d_X: for a pair X_USD, d_X is the
   pair's interest-rate difference (base rate minus quote rate); for a pair
   USD_X, d_X is the negative of the pair's rate difference.
2. At each month-end (last session), rank the nine currencies by d_X.
3. Go long the top three currencies against USD, each with weight 1/6 of NAV.
   For X_USD pairs, buy the pair; for USD_X pairs, short the pair.
4. Go short the bottom three currencies against USD, each with weight 1/6 of
   NAV. For X_USD pairs, short the pair; for USD_X pairs, buy the pair.
5. The other three currencies have weight 0. Gross exposure is 1.0. Hold until
   the next month-end rebalance.

Implementation notes
* d_X comes from ctx.carry on the decision date (r(base) - r(quote)); prices
  are not used for the signal.
* Ranking: currencies are sorted by d_X descending, ties broken alphabetically
  by currency code; the first three are long, the last three short.
* If ctx.carry lacks any of the nine pairs (or a value is not finite), the
  ranking cannot be formed and the strategy holds nothing.
* The engine's forced first decision (not a month-end) uses the same rule.
* The pair -> (currency, sign) mapping is a fixed constant table, so weights()
  does only a handful of dictionary lookups and a sort of nine items.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_SIDE = 3
LEG_WEIGHT = 1.0 / 6.0

# pair -> (currency, sign); sign converts a currency exposure into a pair weight
PAIRS: tuple[tuple[str, str, float], ...] = (
    ("EUR_USD", "EUR", 1.0),
    ("GBP_USD", "GBP", 1.0),
    ("AUD_USD", "AUD", 1.0),
    ("NZD_USD", "NZD", 1.0),
    ("USD_JPY", "JPY", -1.0),
    ("USD_CHF", "CHF", -1.0),
    ("USD_CAD", "CAD", -1.0),
    ("USD_NOK", "NOK", -1.0),
    ("USD_SEK", "SEK", -1.0),
)


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        carry = ctx.carry
        entries: list[tuple[float, str, str, float]] = []
        for pair, currency, sign in PAIRS:
            if pair not in carry:
                return {}
            rate = float(carry[pair])
            if not math.isfinite(rate):
                return {}
            entries.append((sign * rate, currency, pair, sign))

        ranked = sorted(entries, key=lambda e: (-e[0], e[1]))
        out = {pair: 0.0 for pair, _, _ in PAIRS}
        for _, _, pair, sign in ranked[:N_SIDE]:
            out[pair] = float(sign * LEG_WEIGHT)
        for _, _, pair, sign in ranked[-N_SIDE:]:
            out[pair] = float(-sign * LEG_WEIGHT)
        return out
