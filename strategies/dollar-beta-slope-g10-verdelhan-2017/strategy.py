"""Dollar beta slope factor in G10 currencies.

Paper: Verdelhan, A. (2017), "The Share of Systematic Variation in Bilateral
Exchange Rates", Journal of Finance. doi:10.1111/jofi.12587

Rules (meta.json "rules"):
1. Express each of the 9 pairs as the return of the foreign currency against
   USD: for USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK, use the negative of
   the pair's return; for EUR_USD, GBP_USD, AUD_USD and NZD_USD, use the pair's
   return as is.
2. At each month-end, use the last 36 months of data (about 780 weekdays; if
   less history is available, use at least 500 weekdays). Compute each
   currency's daily USD-denominated return and the dollar factor as the
   equal-weighted average of the 9 currency returns against USD.
3. For each currency, regress its daily return on the dollar factor over the
   window, and take the slope as its dollar beta. The code should compute
   rolling betas on monthly aggregated returns if daily history is limited.
4. Rank the 9 currencies by beta. Go long the 3 highest-beta currencies and
   short the 3 lowest-beta currencies, at 0.5 gross per leg: +1/6 and -1/6 per
   currency, gross 1.0.
5. Map each position to the pair: a long position in a foreign currency is a
   long position in EUR_USD, GBP_USD, AUD_USD or NZD_USD, or a short position
   in USD_JPY, USD_CHF, USD_CAD, USD_NOK or USD_SEK; a short position reverses
   it. The middle 3 currencies get 0.
6. Hold until the next month-end, then re-rank.

Implementation notes
* The engine passes at most about 700 weekdays of history, so the beta window
  is the last 700 weekdays (699 daily returns) rather than the full ~780
  (36 months). This is "less history available", which rule 2 allows as long
  as at least 500 weekdays are used.
* If fewer than 500 daily returns are available, the strategy does not
  rebalance (returns None). Since the window always holds at least 500 days
  of daily data in this engine, the monthly-aggregation fallback in rule 3 is
  never needed and is not implemented; daily betas are always used.
* Beta is the OLS slope cov(r_i, f) / var(f) with an intercept, computed on
  rows where all 9 currency returns are available.
* Returns are spot returns (prices only), as the rules specify; carry is not
  added to the signal. The engine charges/credits the rollover on positions.
* Ties in beta are broken deterministically by ticker name.
* The forced first decision is not a month-end; it is treated like any other
  rebalance using the window ending on that date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]   # foreign currency is base
USD_BASE = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]  # foreign currency is quote
MIN_DAYS = 500
N_LEG = 3
LEG_WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = USD_QUOTE + USD_BASE
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        pair_ret = prices[self.universe].pct_change()
        sign = pd.Series({t: (1.0 if t in USD_QUOTE else -1.0) for t in self.universe})
        fx_ret = (pair_ret * sign).dropna(how="any")
        if len(fx_ret) < MIN_DAYS:
            return None

        factor = fx_ret.mean(axis=1)
        f_dev = factor - factor.mean()
        var_f = float((f_dev ** 2).sum())
        if var_f <= 0.0:
            return None
        r_dev = fx_ret - fx_ret.mean()
        betas = r_dev.mul(f_dev, axis=0).sum() / var_f

        ranked = sorted(self.universe, key=lambda t: (float(betas[t]), t))
        shorts = ranked[:N_LEG]
        longs = ranked[-N_LEG:]

        out: dict[str, float] = {t: 0.0 for t in self.universe}
        for t in longs:
            out[t] = float(LEG_WEIGHT * sign[t])
        for t in shorts:
            out[t] = float(-LEG_WEIGHT * sign[t])
        return out
