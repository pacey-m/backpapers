"""Floating-regime G10 currency carry trade.

Paper: Accominotti, O., Cen, J., Chambers, D. and Marsh, I. W. (2019), "Currency
Regimes and the Carry Trade", Journal of Financial and Quantitative Analysis
54(5), 2233-2260. doi:10.1017/s002210901900019x

Rules (meta.json "rules"):
1. Universe: ten currencies, USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD, NOK and SEK.
   A pair (i, j) is any two different currencies among them, giving 45 unordered
   pairs.
2. Form the portfolio at the last session of each month and hold it until the
   next month-end.
3. Signal: for each currency i, take fd_i, its one-month interest rate advantage
   over the US dollar on the decision date (annual rate of i minus the USD rate,
   with fd_USD = 0). This stands in for the paper's one-month forward discount.
4. Volatility of each of the 45 cross rates, using daily data up to and including
   the decision date: sigma = sqrt(261) * (1 - 0.99) * sum over u = 0, 1, 2, ...
   of 0.99^u * |d(t-u)|, where d is the daily change in the log cross rate. Use
   all the history available in the window. This is an exponentially weighted
   mean of absolute returns, not of squared returns.
5. Regime: a pair is floating if sigma is at least 0.04 (4% a year), otherwise it
   is fixed. Fixed pairs get no position. The classification is redone at every
   month-end.
6. Scale: compute A = 2 / (sum over all ten currencies of |fd_i - mean fd|),
   where mean fd is the equal-weighted average of the ten fd values. With this
   factor, the carry trade over all currencies would have long weights summing to
   +1 and short weights summing to -1.
7. Floating carry weights: let omega be the number of floating pairs divided by
   45. The weight of currency i is w_i = A / (10 * omega) * sum over all j that
   form a floating pair with i of (fd_i - fd_j). The weights sum to zero across
   the ten currencies. Do not rescale them again to unit long and short legs. If
   no pair is floating, or A is undefined because all rates are equal, hold
   nothing.
8. Positions: hold each non-USD currency's weight w_i against the dollar. For
   EUR_USD, GBP_USD, AUD_USD and NZD_USD the pair weight is w_i. For USD_JPY,
   USD_CHF, USD_CAD, USD_NOK and USD_SEK the pair weight is -w_i. The dollar's
   weight is the implied other side of these positions.
9. If the sum of the absolute pair weights exceeds 2, scale all pair weights down
   proportionally so that it equals 2 (our choice, forced by the engine's
   leverage limit).

Implementation notes
* Log prices are expressed in USD per unit of currency: log(price) for X_USD,
  -log(price) for USD_X and 0 for USD. A log cross rate is the difference of two
  of these series.
* ctx.carry[pair] is r(base) - r(quote), so fd_i is the carry of X_USD and minus
  the carry of USD_X. If the carry of any of the nine pairs is missing, nothing
  is held.
* lookback = 700 weekdays. The exponential weights are not renormalised; the
  weight left outside a window of this length is about 0.1%.
* The engine's forced initial decision is treated like any other decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# Currency -> (pair against USD, +1 if the currency is the base, -1 if USD is).
LEGS = {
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
CURRENCIES = ["USD", *LEGS]
DECAY = 0.99
DAYS_PER_YEAR = 261
FLOATING_VOL = 0.04
MAX_GROSS = 2.0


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
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if any(pair not in ctx.carry for pair, _ in LEGS.values()):
            return {}

        # fd_i in CURRENCIES order, with fd_USD = 0.
        fd = np.array([0.0] + [sign * float(ctx.carry[pair]) for pair, sign in LEGS.values()])
        if not np.isfinite(fd).all():
            return {}
        dispersion = float(np.abs(fd - fd.mean()).sum())
        if dispersion <= 1e-12:
            return {}
        scale = 2.0 / dispersion

        floating = self._floating_pairs(prices)
        n_currencies = len(CURRENCIES)
        n_pairs = n_currencies * (n_currencies - 1) // 2
        omega = float(floating.sum() / 2) / n_pairs
        if omega <= 0.0:
            return {}

        differences = fd[:, None] - fd[None, :]
        currency_weights = scale / (n_currencies * omega) * (differences * floating).sum(axis=1)

        weights = {
            pair: float(sign * currency_weights[CURRENCIES.index(currency)])
            for currency, (pair, sign) in LEGS.items()
        }
        gross = sum(abs(w) for w in weights.values())
        if gross > MAX_GROSS:
            weights = {pair: w * MAX_GROSS / gross for pair, w in weights.items()}
        return weights

    def _floating_pairs(self, prices: pd.DataFrame) -> np.ndarray:
        """Symmetric boolean matrix: True where the cross rate of (i, j) is floating."""
        log_usd = pd.DataFrame(
            {"USD": 0.0, **{cur: sign * np.log(prices[pair]) for cur, (pair, sign) in LEGS.items()}},
            index=prices.index,
        )
        returns = log_usd[CURRENCIES].diff().to_numpy()

        n = len(CURRENCIES)
        floating = np.zeros((n, n), dtype=bool)
        for i in range(n):
            for j in range(i + 1, n):
                d = returns[:, i] - returns[:, j]
                d = d[np.isfinite(d)]
                decay = DECAY ** np.arange(d.size - 1, -1, -1)  # u = 0 is the latest return
                sigma = np.sqrt(DAYS_PER_YEAR) * (1.0 - DECAY) * float((decay * np.abs(d)).sum())
                floating[i, j] = floating[j, i] = sigma >= FLOATING_VOL
        return floating
