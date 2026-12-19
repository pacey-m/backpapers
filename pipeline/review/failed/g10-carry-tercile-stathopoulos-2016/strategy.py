"""G10 currency carry terciles (interest-rate sorted).

Paper: Stathopoulos, A., Verdelhan, A. and Lustig, H. N. (2016), "Nominal
Exchange Rate Stationarity and Long-Term Bond Returns", working paper
(first public 2013-05). This entry tests only the paper's short-maturity
currency carry benchmark.

Rules (meta.json "rules"):
1. Universe: the nine G10 currencies against USD (EUR, GBP, AUD, NZD, JPY, CHF,
   CAD, NOK, SEK), traded through the pairs listed in instruments.
2. At each month-end (last session of the month), compute each currency's
   interest rate relative to USD from the engine's annual rate difference of
   its pair. For BASE_USD pairs this is the pair's difference as given. For
   USD_QUOTE pairs (JPY, CHF, CAD, NOK, SEK) it is the negative of the pair's
   difference.
3. Rank the nine currencies by this relative rate. The top 3 form the long
   bucket and the bottom 3 the short bucket.
4. Target currency exposure: +1/3 NAV in each long-bucket currency and -1/3 NAV
   in each short-bucket currency, so gross exposure is 2 and net exposure is 0.
5. Convert exposure to pair weights. For BASE_USD pairs the pair weight equals
   the currency exposure. For USD_QUOTE pairs the pair weight is the negative
   of the currency exposure (long JPY means short USD_JPY). Pairs of the middle
   bucket get weight 0.
6. Hold until the next month-end, then re-sort and rebalance. Trades execute at
   the next session close as the engine specifies.

Implementation notes
* ``ctx.carry[pair]`` is r(base) - r(quote) as a yearly fraction, known on the
  decision date, so a currency's rate relative to USD is ``carry["X_USD"]`` or
  ``-carry["USD_X"]``. Only the decision date's value is used.
* Missing data (not specified by the rules): if any of the nine pairs lacks a
  finite carry value, the strategy holds nothing that month (the engine
  contract's guidance for missing carry), rather than ranking a partial set.
* Ties in the relative rate are broken deterministically by the order of the
  currencies in ``universe``.
* The engine's forced first decision (not a month-end) applies the same sort.
* ``prices`` is not used. The method does a constant amount of work (nine
  look-ups and one sort of nine items) and never touches the price window.
* lookback = 21 weekdays: a conventional one-month window; prices are unused,
  so its size does not affect the weights.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = (
    "EUR_USD",
    "GBP_USD",
    "AUD_USD",
    "NZD_USD",
    "USD_JPY",
    "USD_CHF",
    "USD_CAD",
    "USD_NOK",
    "USD_SEK",
)
BUCKET_SIZE = 3
EXPOSURE = 1.0 / 3.0


def _sign(pair: str) -> float:
    """+1 for BASE_USD pairs (currency is the base), -1 for USD_QUOTE pairs."""
    return 1.0 if pair.endswith("_USD") else -1.0


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 21

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        carry = ctx.carry
        flat = {p: 0.0 for p in PAIRS}

        # Relative rate of each currency vs USD, keyed by its pair.
        rel: list[tuple[float, int, str]] = []
        for i, pair in enumerate(PAIRS):
            if pair not in carry:
                return flat
            try:
                value = float(carry[pair])
            except (TypeError, ValueError):
                return flat
            if not math.isfinite(value):
                return flat
            # Sort key: highest relative rate first, ties by universe order.
            rel.append((-_sign(pair) * value, i, pair))

        rel.sort()
        longs = {p for _, _, p in rel[:BUCKET_SIZE]}
        shorts = {p for _, _, p in rel[-BUCKET_SIZE:]}

        out = dict(flat)
        for pair in PAIRS:
            if pair in longs:
                out[pair] = float(_sign(pair) * EXPOSURE)
            elif pair in shorts:
                out[pair] = float(-_sign(pair) * EXPOSURE)
        return out
