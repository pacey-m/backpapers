"""G10 FX carry: long the top 3 / short the bottom 3 yielders.

Paper: Melvin, M. T. and Shand, D. D. (2011), "Active Currency Investing and
Performance Benchmarks", The Journal of Portfolio Management 37(2), 46-59.
doi:10.3905/jpm.2011.37.2.046

Rules (meta.json "rules"):
1. Universe: the ten G10 currencies USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD, NOK
   and SEK, traded through the nine pairs against USD listed in instruments.
2. At each month-end decision date, compute each currency's interest rate
   relative to USD. Set USD = 0. For a pair quoted CCY_USD, the currency's rate
   is the pair's interest-rate difference (CCY minus USD). For a pair quoted
   USD_CCY, the currency's rate is the negative of the pair's difference.
3. Rank all ten currencies, USD included, by this rate. Take the top 3 as longs
   and the bottom 3 as shorts.
4. Each long currency gets +1/3 and each short currency gets -1/3 of NAV,
   expressed as exposure to that currency against USD. If a currency is not in
   the top 3 or bottom 3, its weight is 0.
5. Convert to pair weights. For CCY_USD pairs (EUR, GBP, AUD, NZD), the pair
   weight equals the currency weight. For USD_CCY pairs (JPY, CHF, CAD, NOK,
   SEK), the pair weight is the negative of the currency weight.
6. If USD is among the top 3 or bottom 3, it is the implicit residual leg, so
   the USD pair weights sum to less than the full amount. Gross exposure is at
   most 2.
7. Hold until the next month-end, then re-rank and rebalance. No leverage
   beyond this and no stops.

Implementation notes
* Rates come from ``ctx.carry[pair]`` = r(base) - r(quote), known at the
  decision date. Prices are not used for the signal.
* Ties in the ranking are broken by the currency order listed in rule 1
  (earlier currency ranks higher), so the result is deterministic.
* If ``ctx.carry`` lacks any of the nine pairs, the strategy holds nothing on
  that date (returns {}), as the engine's forex guidance prescribes. The
  extraction notes suggested "no change" instead; holding nothing was chosen
  because it never keeps a position built on stale ranks.
* The engine's one forced initial decision (not a month-end) applies the same
  ranking with the carry known that day.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

N_LEGS = 3
LEG_WEIGHT = 1.0 / 3.0

# Currency order (rule 1), also used for tie-breaking.
CURRENCIES = ["USD", "EUR", "JPY", "GBP", "CHF", "CAD", "AUD", "NZD", "NOK", "SEK"]
# currency -> (pair, sign): currency exposure = sign * pair weight.
PAIRS = {
    "EUR": ("EUR_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "AUD": ("AUD_USD", 1.0),
    "NZD": ("NZD_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "CHF": ("USD_CHF", -1.0),
    "CAD": ("USD_CAD", -1.0),
    "NOK": ("USD_NOK", -1.0),
    "SEK": ("USD_SEK", -1.0),
}


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rates: dict[str, float] = {"USD": 0.0}
        for ccy, (pair, sign) in PAIRS.items():
            diff = ctx.carry.get(pair)
            if diff is None or not pd.notna(diff):
                return {}
            rates[ccy] = sign * float(diff)

        ranked = sorted(CURRENCIES, key=lambda c: (-rates[c], CURRENCIES.index(c)))
        ccy_weight = {c: 0.0 for c in CURRENCIES}
        for c in ranked[:N_LEGS]:
            ccy_weight[c] = LEG_WEIGHT
        for c in ranked[-N_LEGS:]:
            ccy_weight[c] = -LEG_WEIGHT

        return {pair: float(sign * ccy_weight[ccy]) for ccy, (pair, sign) in PAIRS.items()}
