"""Currency prospect-theory value long-short (G10).

Paper: Xu, Q. L., Kozhan, R. and Taylor, M. (2026), "Prospect Theory and Currency
Returns: Empirical Evidence", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109026103469

Rules (meta.json "rules"):
1. Universe: nine currencies against the US dollar (AUD, EUR, GBP, NZD, CAD, CHF,
   JPY, NOK, SEK), traded as AUD_USD, EUR_USD, GBP_USD, NZD_USD, USD_CAD,
   USD_CHF, USD_JPY, USD_NOK and USD_SEK.
2. Express every exchange rate as US dollars per unit of foreign currency, using
   1/price for the USD_xxx pairs. Take the last close of each calendar month.
3. At each month-end, compute for each currency its 60 most recent monthly simple
   spot returns, S(m)/S(m-1) - 1, up to and including the month just ended (61
   month-end prices). Interest rate differentials are not part of the signal. A
   currency without 60 returns is not ranked.
4. Value of each return x: v(x) = x^0.88 if x >= 0, and
   v(x) = -2.25 * (-x)^0.88 if x < 0.
5. Sort the 60 returns from most negative to most positive, each with probability
   1/60. The weighting functions are
   w+(p) = p^0.61 / (p^0.61 + (1-p)^0.61)^(1/0.61) for gains and
   w-(p) = p^0.69 / (p^0.69 + (1-p)^0.69)^(1/0.69) for losses. The i-th worst
   loss has decision weight w-(i/60) - w-((i-1)/60). The r-th best non-negative
   return has decision weight w+(r/60) - w+((r-1)/60). The prospect-theory value
   TK is the sum over all 60 returns of decision weight times v(x).
6. Rank the currencies by TK. The low portfolio (P1) holds the 2 currencies with
   the lowest TK and the high portfolio (P5) the 2 with the highest TK.
7. Long the P1 currencies and short the P5 currencies, equally weighted within
   each side: +50% of NAV in each P1 currency and -50% in each P5 currency. A
   long position means long the foreign currency against the dollar, so for a
   USD_xxx pair the sign of the pair weight is reversed. The other five
   currencies have zero weight.
8. Hold for one month, then recompute TK and rebalance at the next month-end.

Implementation notes
* Month-end prices are the last close of each calendar month in the window. The
  decision date's close is the last one. (On the engine's forced initial
  decision, which is not a month-end, the latest close stands in for it.)
* lookback = 1450 weekdays, which always contains at least 61 month-ends.
* Ties in TK are broken by the order of the instrument list (a stable sort of
  that list by TK).
* If fewer than 5 currencies can be ranked, nothing is held.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_RETURNS = 60
ALPHA = 0.88
LOSS_AVERSION = 2.25
GAMMA_GAIN = 0.61
GAMMA_LOSS = 0.69
N_PER_SIDE = 2
MIN_RANKED = 5
POSITION = 0.50


def _weighting(p: np.ndarray, gamma: float) -> np.ndarray:
    """Tversky-Kahneman probability weighting function."""
    return p ** gamma / (p ** gamma + (1.0 - p) ** gamma) ** (1.0 / gamma)


def _tk_value(returns: np.ndarray) -> float:
    """Prospect-theory value of N_RETURNS equally likely returns."""
    x = np.sort(returns)
    p = np.arange(N_RETURNS + 1) / N_RETURNS
    # Position j in ascending order is the (j+1)-th worst and the (N-j)-th best.
    loss_weights = np.diff(_weighting(p, GAMMA_LOSS))
    gain_weights = np.diff(_weighting(p, GAMMA_GAIN))[::-1]
    decision = np.where(x < 0.0, loss_weights, gain_weights)
    magnitude = np.abs(x) ** ALPHA
    value = np.where(x < 0.0, -LOSS_AVERSION * magnitude, magnitude)
    return float(np.sum(decision * value))


class Strategy(BaseStrategy):
    universe = [
        "AUD_USD",
        "EUR_USD",
        "GBP_USD",
        "NZD_USD",
        "USD_CAD",
        "USD_CHF",
        "USD_JPY",
        "USD_NOK",
        "USD_SEK",
    ]
    rebalance = "M"
    lookback = 1450

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last().iloc[-(N_RETURNS + 1):]

        tk: dict[str, float] = {}
        for pair in self.universe:
            quoted = month_end[pair].to_numpy(dtype=float)
            if len(quoted) < N_RETURNS + 1 or not np.all(np.isfinite(quoted) & (quoted > 0.0)):
                continue
            spot = 1.0 / quoted if pair.startswith("USD_") else quoted  # USD per foreign unit
            tk[pair] = _tk_value(spot[1:] / spot[:-1] - 1.0)

        target = {pair: 0.0 for pair in self.universe}
        if len(tk) < MIN_RANKED:
            return target

        ranked = sorted(tk, key=lambda pair: tk[pair])
        for pair in ranked[:N_PER_SIDE]:
            target[pair] = -POSITION if pair.startswith("USD_") else POSITION
        for pair in ranked[-N_PER_SIDE:]:
            target[pair] = POSITION if pair.startswith("USD_") else -POSITION
        return target
