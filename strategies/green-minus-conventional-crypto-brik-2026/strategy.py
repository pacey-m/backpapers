"""Green-tilted minus conventional crypto basket spread.

Paper: Brik, H. and Feidi, A. (2026), "Are carbon-footprint differentials
priced in cryptocurrency returns? Evidence from green-tilted and conventional
baskets", Managerial Finance. doi:10.1108/mf-03-2026-0206

Rules (meta.json "rules"):
1. Green basket (long leg): ADA-USD, XLM-USD, TRX-USD, EOS-USD, BNB-USD.
   Conventional basket (short leg): BTC-USD, LTC-USD, BCH-USD, ETC-USD,
   XMR-USD, DASH-USD, ZEC-USD.
2. At each weekly rebalance (last session of the week, the Sunday UTC close on
   the 24/7 calendar), set each green coin to weight +0.5/5 = +0.10 and each
   conventional coin to weight -0.5/7 (about -0.0714).
3. Net exposure is zero and gross exposure is 1.0. No signal or lookback is
   used. Hold the weights until the next weekly rebalance.
4. Skip any coin without a price on a decision date and renormalise its
   basket's weights among the coins that have prices, keeping each leg at 0.5
   of NAV in absolute terms.

Implementation notes
* rebalance = "W": on the crypto calendar the engine calls weights on Sundays
  (plus one forced initial decision, which need not be a Sunday). Between
  decisions the holdings drift with prices, as rule 3 says.
* "Has a price" means the decision date's close (last row of ``prices``) is
  finite and positive. The engine normally never passes a missing price, so the
  renormalisation in rule 4 is a safeguard.
* If an entire basket has no prices (not expected), that leg is left at zero
  rather than putting all exposure on the other leg.
* No signal is computed, so lookback is a token 5 days.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

GREEN = ["ADA-USD", "XLM-USD", "TRX-USD", "EOS-USD", "BNB-USD"]
CONVENTIONAL = ["BTC-USD", "LTC-USD", "BCH-USD", "ETC-USD", "XMR-USD", "DASH-USD", "ZEC-USD"]
LEG_SIZE = 0.5


def _priced(last: pd.Series, tickers: list[str]) -> list[str]:
    out = []
    for t in tickers:
        if t in last.index:
            v = float(last[t])
            if math.isfinite(v) and v > 0.0:
                out.append(t)
    return out


class Strategy(BaseStrategy):
    universe = GREEN + CONVENTIONAL
    rebalance = "W"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        green = _priced(last, GREEN)
        conventional = _priced(last, CONVENTIONAL)

        result = {t: 0.0 for t in self.universe}
        for t in green:
            result[t] = LEG_SIZE / len(green)
        for t in conventional:
            result[t] = -LEG_SIZE / len(conventional)
        return result
