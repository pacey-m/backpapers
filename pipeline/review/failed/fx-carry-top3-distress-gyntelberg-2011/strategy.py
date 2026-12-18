"""G10 FX carry basket (top 3 vs bottom 3), tested through distress periods.

Paper: Gyntelberg, J. and Schrimpf, A. (2011), "FX strategies in periods of
distress", BIS Quarterly Review.
https://econpapers.repec.org/article/bisbisqtr/1112e.htm

Rules (meta.json "rules"):
1. Universe: the nine USD pairs listed in instruments, covering EUR, GBP, AUD,
   NZD, JPY, CHF, CAD, NOK and SEK against USD.
2. On the last weekday of each month, read each pair's annual interest-rate
   difference (base minus quote).
3. Convert each pair to the foreign currency's rate minus the USD rate. For
   pairs with USD as the quote (EUR_USD, GBP_USD, AUD_USD, NZD_USD) this is the
   difference as given. For pairs with USD as the base (USD_JPY, USD_CHF,
   USD_CAD, USD_NOK, USD_SEK) it is the negative of the difference.
4. Rank the nine currencies by this rate gap. The top 3 are the long leg and
   the bottom 3 are the short leg.
5. Long leg: for each top-3 currency, take weight +0.25 in the currency against
   USD. For USD_xxx pairs this means a weight of -0.25 in the pair.
6. Short leg: for each bottom-3 currency, take weight -0.25 in the currency
   against USD. For USD_xxx pairs this means a weight of +0.25 in the pair.
7. The three middle currencies get weight 0. Gross exposure is 1.5 and the
   book is roughly dollar-neutral.
8. Hold until the next month-end rebalance. There is no stop-loss or
   volatility scaling.

Implementation notes
* rebalance = "M": on the forex calendar the last session of the month is its
  last weekday. The engine's forced first decision is not a month-end; the
  same ranking is applied there.
* Rate gaps come from ctx.carry (r(base) - r(quote), known on the decision
  date). Prices are not used; ``weights`` does a fixed, tiny amount of work
  (nine lookups and one sort), independent of the size of ``prices``.
* Missing data (from the extraction notes): currencies whose rate is missing
  or not a finite number are left out of the ranking. If fewer than 6
  currencies have a valid rate, the previous weights are kept (return None).
* Ties in the rate gap are broken deterministically by pair name.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

USD_QUOTE = ("EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD")
USD_BASE = ("USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK")
PAIRS = USD_QUOTE + USD_BASE
# +1 if a long position in the foreign currency is a long position in the pair.
SIGN = {**{p: 1.0 for p in USD_QUOTE}, **{p: -1.0 for p in USD_BASE}}
N_LEG = 3
LEG_WEIGHT = 0.25
MIN_VALID = 2 * N_LEG


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 22

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        carry = ctx.carry
        gaps: list[tuple[float, str]] = []
        for pair in PAIRS:
            if pair not in carry:
                continue
            try:
                value = float(carry[pair])
            except (TypeError, ValueError):
                continue
            if not math.isfinite(value):
                continue
            # Foreign rate minus USD rate.
            gaps.append((SIGN[pair] * value, pair))

        if len(gaps) < MIN_VALID:
            return None  # hold previous weights

        ranked = [pair for _, pair in sorted(gaps, key=lambda g: (-g[0], g[1]))]
        longs = ranked[:N_LEG]
        shorts = ranked[-N_LEG:]

        out: dict[str, float] = {pair: 0.0 for pair in PAIRS}
        for pair in longs:
            out[pair] = float(SIGN[pair] * LEG_WEIGHT)
        for pair in shorts:
            out[pair] = float(-SIGN[pair] * LEG_WEIGHT)
        return out
