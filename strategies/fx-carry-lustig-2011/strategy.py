"""G10 currency carry trade: long high-interest currencies, short low-interest ones.

Paper: Lustig, H., Roussanov, N. and Verdelhan, A. (2011), "Common Risk Factors
in Currency Markets", Review of Financial Studies 24(11), 3731-3777.
doi:10.1093/rfs/hhr068

Rules (meta.json "rules"):
1. Universe: the ten G10 currencies (USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD, NOK,
   SEK), traded through the nine pairs against the US dollar.
2. On the last weekday of each month, rank the ten currencies by their short-term
   interest rate known that day. A currency's rate relative to the dollar is
   ctx.carry of its pair against USD (r(base) - r(quote)), with the sign turned
   when the dollar is the base; the dollar's own is 0.
3. Go long the three highest-rate currencies and short the three lowest, each
   with 1/6 of NAV (gross exposure 100%, net zero). Ties are broken by the
   currency order in rule 1.
4. Express the positions as pair weights: a currency X quoted against the
   dollar (EUR_USD, GBP_USD, AUD_USD, NZD_USD) gets its own weight; a currency
   for which the dollar is the base (USD_JPY, USD_CHF, USD_CAD, USD_NOK,
   USD_SEK) gets minus its weight. A long or short dollar position needs no
   pair: it is what the other weights leave over.
5. If the rates are unknown (no carry), hold nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

CURRENCIES = ("USD", "EUR", "JPY", "GBP", "CHF", "CAD", "AUD", "NZD", "NOK", "SEK")
PAIR = {"EUR": ("EUR_USD", 1.0), "GBP": ("GBP_USD", 1.0), "AUD": ("AUD_USD", 1.0), "NZD": ("NZD_USD", 1.0),
        "JPY": ("USD_JPY", -1.0), "CHF": ("USD_CHF", -1.0), "CAD": ("USD_CAD", -1.0),
        "NOK": ("USD_NOK", -1.0), "SEK": ("USD_SEK", -1.0)}
N_SIDE = 3


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if not all(p in ctx.carry for p, _ in PAIR.values()):
            return {}
        rel = {"USD": 0.0}
        for ccy, (pair, sign) in PAIR.items():
            rel[ccy] = sign * float(ctx.carry[pair])
        order = sorted(CURRENCIES, key=lambda c: (-rel[c], CURRENCIES.index(c)))
        exposure = {c: 0.0 for c in CURRENCIES}
        for c in order[:N_SIDE]:
            exposure[c] = 1.0 / (2 * N_SIDE)
        for c in order[-N_SIDE:]:
            exposure[c] = -1.0 / (2 * N_SIDE)
        return {pair: sign * exposure[ccy] for ccy, (pair, sign) in PAIR.items()}
