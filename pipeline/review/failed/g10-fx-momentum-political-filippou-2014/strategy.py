"""G10 currency momentum (political-risk paper baseline).

Paper: Filippou, I., Gozluklu, A. E. and Taylor, M. (2018), "Global Political
Risk and Currency Momentum", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109018000686

Rules (meta.json "rules"):
1. Universe: nine pairs, each a G10 currency against USD (EUR_USD, GBP_USD,
   AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK).
2. At each month-end, compute each currency's return against USD over the
   previous 21 weekdays (1 month). For USD_XXX pairs, the currency's strength
   against USD is the inverse of the pair's return, so use -log(P_t / P_{t-21});
   for XXX_USD pairs use log(P_t / P_{t-21}).
3. Rank the nine currencies by this return. Go long the top 3 (winners) and
   short the bottom 3 (losers), each at weight 1/3 of the long leg and 1/3 of
   the short leg, scaled so that gross exposure is 1.0 (0.5 long, 0.5 short,
   i.e. each position is 1/6).
4. To express a currency position in pair weights: a long on currency XXX is a
   long on XXX_USD or a short on USD_XXX; a short on XXX is the opposite. The
   middle 3 currencies get weight 0.
5. Hold until the next month-end rebalance.

Implementation notes
* Forex runs on the weekday calendar, so 21 rows of ``prices`` are 21 weekdays:
  P_t is the decision date's close (last row) and P_{t-21} is 21 rows earlier.
* Ties in the ranking are broken by the order of ``universe`` (stable sort), so
  the result is deterministic.
* Carry is not part of the rules and is ignored in the signal (the engine still
  credits/charges the rollover on held positions).
* If any price is missing or non-positive (should not happen), the strategy
  holds nothing for that month, since the ranking needs all nine currencies.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close.
* Fully vectorised (numpy on two rows of nine prices), so each call is O(1).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 21
N_SELECT = 3
POSITION = 1.0 / 6.0

UNIVERSE = [
    "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
    "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
]
# +1 when USD is the quote (pair return = currency strength), -1 when USD is the base.
SIGN = np.array([-1.0 if p.startswith("USD_") else 1.0 for p in UNIVERSE])


class Strategy(BaseStrategy):
    universe = list(UNIVERSE)
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        arr = prices[UNIVERSE].to_numpy(dtype=float)
        p1 = arr[-1]
        p0 = arr[-1 - FORMATION]
        if not (np.all(np.isfinite(p1)) and np.all(np.isfinite(p0))
                and np.all(p1 > 0.0) and np.all(p0 > 0.0)):
            return {}

        strength = SIGN * np.log(p1 / p0)
        # Strongest first; stable sort breaks ties by universe order.
        order = np.argsort(-strength, kind="stable")

        currency_w = np.zeros(len(UNIVERSE))
        currency_w[order[:N_SELECT]] = POSITION
        currency_w[order[-N_SELECT:]] = -POSITION
        pair_w = currency_w * SIGN
        return {pair: float(w) for pair, w in zip(UNIVERSE, pair_w)}
