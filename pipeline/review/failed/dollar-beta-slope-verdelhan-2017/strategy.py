"""Dollar beta slope factor in G10 currencies.

Paper: Verdelhan, A. (2017), "The Share of Systematic Variation in Bilateral
Exchange Rates", The Journal of Finance. doi:10.1111/jofi.12587

Rules (meta.json "rules"):
1. Express every currency as its USD value: for EUR_USD, GBP_USD, AUD_USD and
   NZD_USD use the pair's daily return; for USD_JPY, USD_CHF, USD_CAD, USD_NOK
   and USD_SEK use the negative of the pair's daily return (log returns).
2. At each month-end, take the last 260 weekdays (about 12 months) of daily
   USD-value returns for the nine currencies.
3. Compute the dollar factor as the equal-weighted average of the nine
   currencies' daily USD-value returns.
4. For each currency, regress its daily USD-value returns on the dollar factor
   with OLS and take the slope as its dollar beta.
5. Rank the nine currencies by beta. Go long the 3 highest-beta currencies and
   short the 3 lowest-beta ones, each at weight 1/3 of the gross-1 leg, so the
   long leg is +0.5 and the short leg is -0.5 in total (gross exposure 1).
6. To go long a currency whose USD value is the pair's base (EUR, GBP, AUD,
   NZD), take a positive weight in the pair. For USD_xxx pairs (JPY, CHF, CAD,
   NOK, SEK), take a negative weight in the pair to be long the foreign
   currency, and a positive weight to be short it.
7. Hold until the next month-end rebalance, when the ranking is recomputed.
   Always fully invested in this long-short book.

Implementation notes
* 260 daily log returns need 261 prices; lookback = 280 weekdays leaves room.
  With fewer than 261 rows, missing/non-positive prices or a degenerate factor
  the strategy holds nothing.
* The dollar factor includes the currency itself (extraction notes).
* OLS slope = cov(r_i, f) / var(f); the intercept does not affect the slope.
* Each currency in a leg gets 0.5 / 3 = 1/6 of NAV. Ties in beta are broken
  deterministically by ticker name.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest 260 returns.
* Computation is done with plain numpy arrays for speed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 260
N_LEG = 3
LEG_GROSS = 0.5
USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_BASE = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
UNIVERSE = USD_QUOTE + USD_BASE
SIGNS = np.array([1.0] * len(USD_QUOTE) + [-1.0] * len(USD_BASE))


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW + 1:
            return {}
        px = prices.loc[:, UNIVERSE].to_numpy(dtype=float, copy=True)[-(WINDOW + 1):]
        if not np.all(np.isfinite(px)) or np.any(px <= 0.0):
            return {}
        usd_val = np.diff(np.log(px), axis=0) * SIGNS  # (260, 9)
        factor = usd_val.mean(axis=1)
        f_dm = factor - factor.mean()
        var_f = float(np.dot(f_dm, f_dm))
        if not np.isfinite(var_f) or var_f <= 0.0:
            return {}
        r_dm = usd_val - usd_val.mean(axis=0)
        betas = (f_dm @ r_dm) / var_f
        if not np.all(np.isfinite(betas)):
            return {}

        ranked = sorted(range(len(UNIVERSE)), key=lambda i: (-float(betas[i]), UNIVERSE[i]))
        longs = ranked[:N_LEG]
        shorts = ranked[-N_LEG:]
        w = LEG_GROSS / N_LEG
        out: dict[str, float] = {t: 0.0 for t in UNIVERSE}
        for i in longs:
            out[UNIVERSE[i]] = float(w * SIGNS[i])
        for i in shorts:
            out[UNIVERSE[i]] = float(-w * SIGNS[i])
        return out
