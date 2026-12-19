"""G10 currency carry from the uncovered interest parity violation.

Paper: Bansal, R. and Shaliastovich, I. (2012), "A Long-Run Risks Explanation of
Predictability Puzzles in Bond and Currency Markets", Review of Financial
Studies 26(1), 1-33. doi:10.1093/rfs/hhs108

Rules (meta.json "rules"):
1. Universe: the nine USD pairs listed in instruments (EUR, GBP, AUD, NZD, JPY,
   CHF, CAD, NOK, SEK, each against USD).
2. At each month-end session, read each pair's annual interest-rate difference
   (base-currency rate minus quote-currency rate).
3. Convert it to a currency-versus-USD carry score: for pairs quoted XXX_USD
   (EUR, GBP, AUD, NZD) the score is the pair's rate difference; for pairs
   quoted USD_XXX (JPY, CHF, CAD, NOK, SEK) the score is minus the pair's rate
   difference. The score equals the foreign currency's rate minus the USD rate.
4. Rank the nine currencies by score. The top three are the long currencies and
   the bottom three are the short currencies.
5. Target weights: each long currency has exposure +1/3 against USD and each
   short currency has exposure -1/3 against USD. For XXX_USD pairs the pair
   weight equals the currency exposure. For USD_XXX pairs the pair weight is the
   opposite sign of the currency exposure. The three middle currencies get 0.
   Gross exposure is 2, with the USD leg roughly offsetting.
6. Hold until the next month-end rebalance. The strategy is always invested and
   long-short.

Implementation notes
* The rate difference is ``ctx.carry[pair]`` = r(base) - r(quote), known on the
  decision date. Prices are not used for the signal.
* ``ctx.carry`` is read exactly once (copied into a plain dict) so each call does
  a constant, tiny amount of work.
* Ties: currencies are ordered by score descending, ties broken alphabetically
  by currency code; the first three are long and the last three short.
* If ``ctx.carry`` lacks a pair (or holds a non-finite value), the ranking is
  incomplete and the strategy holds nothing on that date.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the carry known on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# (currency, pair, sign of pair weight per unit of currency exposure),
# listed in alphabetical order of currency code for deterministic tie-breaks.
PAIRS = [
    ("AUD", "AUD_USD", 1.0),
    ("CAD", "USD_CAD", -1.0),
    ("CHF", "USD_CHF", -1.0),
    ("EUR", "EUR_USD", 1.0),
    ("GBP", "GBP_USD", 1.0),
    ("JPY", "USD_JPY", -1.0),
    ("NOK", "USD_NOK", -1.0),
    ("NZD", "NZD_USD", 1.0),
    ("SEK", "USD_SEK", -1.0),
]
N_LEG = 3
EXPOSURE = 1.0 / 3.0


def _sort_key(item: tuple[float, str, str, float]) -> tuple[float, str]:
    return (-item[0], item[1])


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 21

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        carry = dict(ctx.carry)
        items: list[tuple[float, str, str, float]] = []
        for ccy, pair, sign in PAIRS:
            if pair not in carry:
                return {}
            diff = float(carry[pair])
            if not math.isfinite(diff):
                return {}
            items.append((sign * diff, ccy, pair, sign))

        ranked = sorted(items, key=_sort_key)
        out = {pair: 0.0 for pair in self.universe}
        for _, _, pair, sign in ranked[:N_LEG]:
            out[pair] = float(sign * EXPOSURE)
        for _, _, pair, sign in ranked[-N_LEG:]:
            out[pair] = float(-sign * EXPOSURE)
        return out
