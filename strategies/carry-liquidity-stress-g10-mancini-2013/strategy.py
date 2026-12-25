"""G10 carry trade with a liquidity-stress proxy filter.

Paper: Mancini, L., Ranaldo, A. and Wrampelmeyer, J. (2013), "Liquidity in the
Foreign Exchange Market: Measurement, Commonality, and Risk Premiums",
The Journal of Finance 68(5), 1805-1841. doi:10.1111/jofi.12053

Rules (meta.json "rules"):
1. Universe: the ten G10 currencies (USD plus the currencies of the nine USD
   pairs listed). Rebalance on the last weekday of each month.
2. For each non-USD currency, read the annual interest-rate difference of its
   USD pair on the decision date and convert it to the currency's rate minus
   the USD rate (for USD_xxx pairs the currency is the quote and its rate
   differential is the negative of the pair's). USD has a differential of 0.
3. Rank the ten currencies by this differential. Currency weight +1/3 for each
   of the top 3 and -1/3 for each of the bottom 3 (zero for the rest). USD may
   fall in either leg or in the middle.
4. Convert currency weights to pair weights: for a pair with the currency as
   base (EUR_USD, GBP_USD, AUD_USD, NZD_USD), the pair weight equals the
   currency weight. For a pair with the currency as quote (USD_JPY, USD_CHF,
   USD_CAD, USD_NOK, USD_SEK), the pair weight equals minus the currency
   weight. The USD weight is implicit.
5. Liquidity-stress proxy: each weekday compute the cross-sectional mean of the
   absolute daily log returns of the nine pairs. Take its 20-day average, and
   compare it with its own mean and standard deviation over the previous 250
   weekdays to get a z-score.
6. If the z-score on the decision date exceeds 1.5, hold no positions (all
   weights 0) until the next month-end decision; otherwise hold the carry
   portfolio.
7. Weights are held unchanged between month-end decisions. Gross exposure is
   at most 2.

Implementation notes
* ctx.carry[pair] = r(base) - r(quote). Currency X vs USD: carry["X_USD"] or
  -carry["USD_X"]. If any of the nine pairs is missing from ctx.carry, hold
  nothing (the ranking cannot be formed).
* Ties in the ranking are broken by currency code (alphabetical), so the
  output is deterministic.
* "Previous 250 weekdays" excludes the decision date: the z-score compares
  today's 20-day average with the mean and sample standard deviation (ddof=1)
  of the 20-day average over the 250 weekdays before it.
* If fewer than 251 values of the 20-day average are available (about 271
  prices), or the standard deviation is zero/undefined, the filter is skipped
  and the carry portfolio is held (as instructed in the extraction notes).
* lookback = 300 weekdays covers the 271 prices the filter needs.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_LEG = 3
LEG_WEIGHT = 1.0 / 3.0
AVG_WINDOW = 20
Z_WINDOW = 250
Z_THRESHOLD = 1.5

BASE_PAIRS = {"EUR": "EUR_USD", "GBP": "GBP_USD", "AUD": "AUD_USD", "NZD": "NZD_USD"}
QUOTE_PAIRS = {"JPY": "USD_JPY", "CHF": "USD_CHF", "CAD": "USD_CAD",
               "NOK": "USD_NOK", "SEK": "USD_SEK"}


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
                "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
    rebalance = "M"
    lookback = 300

    def _stressed(self, prices: pd.DataFrame) -> bool:
        logret = np.log(prices[self.universe]).diff()
        proxy = logret.abs().mean(axis=1, skipna=False).dropna()
        avg = proxy.rolling(AVG_WINDOW).mean().dropna()
        if len(avg) < Z_WINDOW + 1:
            return False
        hist = avg.iloc[-(Z_WINDOW + 1):-1]
        mu = float(hist.mean())
        sd = float(hist.std())
        if not np.isfinite(sd) or sd <= 0.0:
            return False
        z = (float(avg.iloc[-1]) - mu) / sd
        return bool(np.isfinite(z) and z > Z_THRESHOLD)

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if any(p not in ctx.carry for p in self.universe):
            return flat
        if self._stressed(prices):
            return flat

        diff: dict[str, float] = {"USD": 0.0}
        for ccy, pair in BASE_PAIRS.items():
            diff[ccy] = float(ctx.carry[pair])
        for ccy, pair in QUOTE_PAIRS.items():
            diff[ccy] = -float(ctx.carry[pair])
        if not all(np.isfinite(v) for v in diff.values()):
            return flat

        ranked = sorted(diff, key=lambda c: (-diff[c], c))
        ccy_w = {c: 0.0 for c in ranked}
        for c in ranked[:N_LEG]:
            ccy_w[c] = LEG_WEIGHT
        for c in ranked[-N_LEG:]:
            ccy_w[c] = -LEG_WEIGHT

        out = dict(flat)
        for ccy, pair in BASE_PAIRS.items():
            out[pair] = float(ccy_w[ccy])
        for ccy, pair in QUOTE_PAIRS.items():
            out[pair] = float(-ccy_w[ccy])
        return out
