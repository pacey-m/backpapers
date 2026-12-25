"""Carry trade funded in EUR and JPY, invested in high-yield G10 currencies.

Paper: Mikhaylov, A. Y., Sokolinskaya, N. E. and Nyangarika, A. M. (2018),
"Optimal Carry Trade Strategy Based on Currencies of Energy and Developed
Economies", Journal of Reviews on Global Economics 7.
doi:10.6000/1929-7092.2018.07.54

Rules (meta.json "rules"):
1. Decide on the last session of each month. Candidate lending currencies are
   AUD, NZD, GBP, NOK and CAD. Funding currencies are EUR and JPY.
2. For each lending currency, compute the interest-rate difference against the
   funding basket, which is the average of EUR and JPY rates. Use the pair
   interest-rate differentials provided by the engine, combined through USD:
   rate(X) - rate(USD) for each pair.
3. Select the 2 lending currencies with the highest rate; hold each long against
   USD with weight +0.25 (via AUD_USD, NZD_USD, GBP_USD long, or USD_CAD,
   USD_NOK short as the pair convention requires).
4. Fund by shorting EUR and JPY against USD with weight -0.25 each: short
   EUR_USD and short JPY (long USD_JPY).
5. Gross exposure is 1.0. Hold until the next month-end, then re-select. If the
   2 selected currencies have a rate no higher than the funding average, hold
   no position (cash).

Implementation notes
* Each currency's rate relative to USD comes from ctx.carry:
  rate(X) - rate(USD) = carry["X_USD"] when USD is the quote, and
  -carry["USD_X"] when USD is the base. The funding average is the mean of the
  EUR and JPY rates relative to USD; subtracting the common rate(USD) does not
  change the ranking or the comparison.
* Rule 5's cash condition is read literally: hold cash only if both selected
  currencies have a rate no higher than the funding average (equivalently, the
  highest-rate lender is not above it). Otherwise the full book is held.
* Ties in the ranking are broken by the fixed candidate order below.
* If ctx.carry lacks any pair the rules need, hold nothing.
* Prices are not used; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

N_LENDERS = 2
LEG_WEIGHT = 0.25

# currency -> (pair, sign): rate(X) - rate(USD) = sign * carry[pair];
# a long position in X against USD is weight sign * w on pair.
LENDERS = {
    "AUD": ("AUD_USD", 1.0),
    "NZD": ("NZD_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "NOK": ("USD_NOK", -1.0),
    "CAD": ("USD_CAD", -1.0),
}
FUNDERS = {
    "EUR": ("EUR_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
}


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "USD_JPY", "AUD_USD", "NZD_USD", "GBP_USD", "USD_CAD", "USD_NOK"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        needed = [p for p, _ in LENDERS.values()] + [p for p, _ in FUNDERS.values()]
        if any(p not in ctx.carry for p in needed):
            return {}
        rate = {c: s * float(ctx.carry[p]) for c, (p, s) in {**LENDERS, **FUNDERS}.items()}
        if any(v != v for v in rate.values()):  # NaN guard
            return {}

        funding_avg = (rate["EUR"] + rate["JPY"]) / 2.0
        order = list(LENDERS)
        ranked = sorted(order, key=lambda c: (-rate[c], order.index(c)))
        selected = ranked[:N_LENDERS]
        if all(rate[c] <= funding_avg for c in selected):
            return {}

        out: dict[str, float] = {}
        for c in selected:
            pair, sign = LENDERS[c]
            out[pair] = sign * LEG_WEIGHT
        for c, (pair, sign) in FUNDERS.items():
            out[pair] = -sign * LEG_WEIGHT  # short the funding currency vs USD
        return {k: float(v) for k, v in out.items()}
