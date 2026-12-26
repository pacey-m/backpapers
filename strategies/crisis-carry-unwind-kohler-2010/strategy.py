"""Short carry in currency stress periods.

Paper: Kohler, M. (2010), "Exchange Rates During Financial Crises", BIS Quarterly
Review, March 2010. https://www.bis.org/publ/qtrpdf/r_qt1003f.htm
(The trading rule is our own derivation from the article's finding.)

Rules (meta.json "rules"):
1. Decide on the last session of each week, using daily closes up to and
   including that date.
2. For each of the nine foreign currencies, form its daily log return against the
   US dollar: the log return of the pair for EUR_USD, GBP_USD, AUD_USD and
   NZD_USD, and minus the log return of the pair for USD_JPY, USD_CHF, USD_CAD,
   USD_NOK and USD_SEK.
3. For each day, compute each currency's realised volatility as the standard
   deviation of its last 21 daily returns, annualised with the square root of 260.
   The stress measure V is the simple average of the nine volatilities.
4. The market is in stress if today's V is strictly above the 80th percentile of
   the daily values of V over the last 500 sessions, today included.
5. If the market is not in stress, set all weights to zero.
6. If the market is in stress, take each currency's annual interest rate minus
   the US rate on the decision date (the pair's rate difference for the X_USD
   pairs, its negative for the USD_X pairs), and include the US dollar itself
   with a value of zero.
7. Rank these ten currencies by that value. Give each of the three highest an
   exposure of -1/3 of NAV and each of the three lowest an exposure of +1/3 of
   NAV. The other four get zero.
8. Turn currency exposures into pair weights: for an X_USD pair the weight equals
   the currency's exposure; for a USD_X pair it is minus the exposure. If the US
   dollar is among the selected six, it needs no order of its own, and its slot
   is left without a pair.
9. Gross exposure is therefore at most 2 times NAV. Positions are reset to the
   target weights each week.

Implementation notes
* 500 values of V, each from 21 returns, need 520 returns, i.e. 521 closes. With
  less history, or any missing price in that window, all weights are zero.
* The standard deviation is the sample one (ddof = 1).
* The 80th percentile uses numpy's default linear interpolation.
* ctx.carry[pair] is r(base) - r(quote). If it is missing (or not finite) for any
  pair, the ranking cannot be formed and all weights are zero.
* Ranking ties are broken by the order EUR, GBP, AUD, NZD, USD, JPY, CHF, CAD,
  NOK, SEK (stable sort of one descending ranking: the first three are the
  highest, the last three the lowest).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 21
STRESS_WINDOW = 500
STRESS_PERCENTILE = 80.0
ANNUALISATION = 260.0
PRICE_ROWS = STRESS_WINDOW + VOL_WINDOW  # 520 returns need 521 closes
LEG_SIZE = 3
LEG_EXPOSURE = 1.0 / 3.0

# Currency order used to break ranking ties.
CURRENCIES = ["EUR", "GBP", "AUD", "NZD", "USD", "JPY", "CHF", "CAD", "NOK", "SEK"]
# Foreign currency -> (pair, sign). Sign +1: X_USD pair; -1: USD_X pair.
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
        "EUR_USD",
        "GBP_USD",
        "AUD_USD",
        "NZD_USD",
        "USD_JPY",
        "USD_CHF",
        "USD_CAD",
        "USD_NOK",
        "USD_SEK",
    ]
    rebalance = "W"
    lookback = PRICE_ROWS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in self.universe}

        window = prices[self.universe].iloc[-PRICE_ROWS:]
        if len(window) < PRICE_ROWS or bool(window.isna().any().any()):
            return flat

        signs = pd.Series({pair: sign for pair, sign in PAIRS.values()})
        returns = np.log(window).diff().iloc[1:] * signs[self.universe]
        vols = returns.rolling(VOL_WINDOW).std() * math.sqrt(ANNUALISATION)
        stress = vols.iloc[VOL_WINDOW - 1:].mean(axis=1).to_numpy()
        threshold = float(np.percentile(stress, STRESS_PERCENTILE))
        if not float(stress[-1]) > threshold:
            return flat

        rate_gap = {"USD": 0.0}
        for currency, (pair, sign) in PAIRS.items():
            carry = ctx.carry.get(pair)
            if carry is None or not math.isfinite(carry):
                return flat
            rate_gap[currency] = sign * float(carry)

        ranked = sorted(CURRENCIES, key=lambda c: -rate_gap[c])
        exposure = {currency: 0.0 for currency in CURRENCIES}
        for currency in ranked[:LEG_SIZE]:
            exposure[currency] = -LEG_EXPOSURE
        for currency in ranked[-LEG_SIZE:]:
            exposure[currency] = LEG_EXPOSURE

        return {
            pair: (sign * exposure[currency] if exposure[currency] != 0.0 else 0.0)
            for currency, (pair, sign) in PAIRS.items()
        }
