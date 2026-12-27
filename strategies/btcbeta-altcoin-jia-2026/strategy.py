"""Low-minus-high bitcoin beta across altcoins.

Paper: Jia, B., Goodell, J. W. and Shen, D. (2026), "Identifying the Disruption
Premium: Evidencing the Role of Retail Investor Biases in the Chinese Market",
Journal of International Financial Management and Accounting.
doi:10.1111/jifm.70023

Rules (meta.json "rules"):
1. Traded coins are ETH, XRP, BNB, ADA, DOGE, TRX, LINK, LTC, BCH, XLM, XMR,
   ETC, DASH, ZEC and NEO (all against USD). BTC-USD is a signal only and always
   has zero weight.
2. Decide on the last calendar day of each month, using daily closes up to and
   including that day.
3. A coin is eligible if both it and BTC-USD have a valid close on each of the
   last 31 days, giving 30 daily simple returns.
4. For each eligible coin, compute its bitcoin beta: the slope of an OLS
   regression, with intercept, of the coin's 30 daily returns on BTC-USD's 30
   daily returns over the same days (covariance divided by the variance of BTC
   returns). No risk-free rate is subtracted.
5. Rank the eligible coins by beta from lowest to highest, breaking ties by
   ticker name. Let k be the number of eligible coins divided by 3, rounded down.
6. Go long the k lowest-beta coins, equally weighted, for a total of +50% of NAV.
7. Short the k highest-beta coins, equally weighted, for a total of -50% of NAV.
8. All other coins and BTC-USD have zero weight. If fewer than 6 coins are
   eligible, hold no positions.
9. Hold the positions until the next month-end rebalance.

Implementation notes
* A valid close is a finite, positive number. Prices are not forward-filled.
* Ties: coins are sorted once, ascending by (beta, ticker). The long leg is the
  first k of that order and the short leg is the last k.
* If BTC-USD data is incomplete or its return variance is zero, no positions are
  held.
* The engine's one forced initial decision, just before the reporting start, may
  not be a month-end. It applies the same rules to the latest 31 closes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "BTC-USD"
COINS = [
    "ETH-USD",
    "XRP-USD",
    "BNB-USD",
    "ADA-USD",
    "DOGE-USD",
    "TRX-USD",
    "LINK-USD",
    "LTC-USD",
    "BCH-USD",
    "XLM-USD",
    "XMR-USD",
    "ETC-USD",
    "DASH-USD",
    "ZEC-USD",
    "NEO-USD",
]
CLOSES = 31
MIN_ELIGIBLE = 6
FRACTION_DIVISOR = 3
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = [SIGNAL, *COINS]
    rebalance = "M"
    lookback = CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        closes = prices.iloc[-CLOSES:]
        if len(closes) < CLOSES:
            return target

        valid = (np.isfinite(closes) & (closes > 0.0)).all()
        if not valid[SIGNAL]:
            return target
        eligible = [t for t in COINS if valid[t]]
        if len(eligible) < MIN_ELIGIBLE:
            return target

        returns = closes[[SIGNAL, *eligible]].pct_change().iloc[1:]
        demeaned = returns - returns.mean()
        btc = demeaned[SIGNAL]
        btc_sum_sq = float((btc ** 2).sum())
        if not btc_sum_sq > 0.0:
            return target

        # OLS slope with intercept: cov(coin, BTC) / var(BTC).
        beta = {t: float((demeaned[t] * btc).sum()) / btc_sum_sq for t in eligible}
        ranked = sorted(eligible, key=lambda t: (beta[t], t))
        k = len(ranked) // FRACTION_DIVISOR

        for ticker in ranked[:k]:
            target[ticker] = LEG_WEIGHT / k
        for ticker in ranked[-k:]:
            target[ticker] = -LEG_WEIGHT / k
        return target
