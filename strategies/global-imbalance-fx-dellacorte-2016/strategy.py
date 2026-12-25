"""Global imbalance currency spread (debtor minus creditor G10).

Paper: Della Corte, P., Riddiough, S. and Sarno, L. (2016), "Currency Premia
and Global Imbalances", Review of Financial Studies 29(8), 2161-2193.
doi:10.1093/rfs/hhw038

Rules (meta.json "rules"):
1. Debtor (long) group: AUD, NZD, GBP, SEK. Creditor (short) group: CHF, JPY,
   NOK, EUR. The grouping is fixed over time and based on the typical ranking
   of net foreign assets and domestic-currency liability shares among G10
   countries.
2. At each month-end, hold target weights of +0.25 notional in each debtor
   currency and -0.25 in each creditor currency, giving a gross exposure of
   2.0 and a net exposure of 0 in the dollar legs.
3. Express the weights through the listed pairs. Long AUD_USD +0.25, long
   NZD_USD +0.25, long GBP_USD +0.25. Short USD_SEK -0.25 (long SEK). Long
   USD_CHF +0.25 (short CHF), long USD_JPY +0.25 (short JPY), long USD_NOK
   +0.25 (short NOK). Short EUR_USD -0.25 (short EUR).
4. Hold the weights unchanged between month-ends. The rollover earned or paid
   on each position is handled by the engine.

Implementation notes
* The targets do not depend on prices, so every decision (each month-end, and
  the engine's forced first decision, which is not a month-end) returns the
  same fixed weights. Monthly rebalancing back to these targets undoes drift.
* Signs follow the BASE_QUOTE convention: a currency X is held long against
  the dollar with +w on X_USD or -w on USD_X, and short with the opposite sign.
* Gross exposure is exactly 2.0 (8 x 0.25), the engine's maximum.
* lookback is minimal because no price history is used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG = 0.25

TARGETS: dict[str, float] = {
    # Debtor currencies (long)
    "AUD_USD": +LEG,   # long AUD
    "NZD_USD": +LEG,   # long NZD
    "GBP_USD": +LEG,   # long GBP
    "USD_SEK": -LEG,   # long SEK
    # Creditor currencies (short)
    "USD_CHF": +LEG,   # short CHF
    "USD_JPY": +LEG,   # short JPY
    "USD_NOK": +LEG,   # short NOK
    "EUR_USD": -LEG,   # short EUR
}


class Strategy(BaseStrategy):
    universe = [
        "AUD_USD",
        "NZD_USD",
        "GBP_USD",
        "USD_SEK",
        "USD_CHF",
        "USD_JPY",
        "USD_NOK",
        "EUR_USD",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: float(TARGETS[t]) for t in self.universe}
