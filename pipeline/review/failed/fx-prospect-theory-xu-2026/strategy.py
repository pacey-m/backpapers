"""Currency prospect-theory value long-short (G10).

Paper: Xu, Q. L., Kozhan, R. and Taylor, M. (2026), "Prospect Theory and Currency
Returns: Empirical Evidence", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109026103469

Rules (meta.json "rules"):
1. Universe: the euro, yen, pound, Swiss franc, Canadian dollar, Australian
   dollar, New Zealand dollar, Norwegian krone and Swedish krona, each against
   the US dollar. For each, define the spot rate S as US dollars per unit of the
   foreign currency: the pair's price for EUR_USD, GBP_USD, AUD_USD and NZD_USD,
   and one divided by the price for USD_JPY, USD_CHF, USD_CAD, USD_NOK and
   USD_SEK.
2. On the last session of each month, take the last daily S of each calendar
   month and compute the 60 most recent monthly simple spot returns
   S(m)/S(m-1) - 1, ending with the current month (61 month-end values). Interest
   differentials are not part of these returns.
3. Compute each currency's prospect-theory value from its 60 returns, sorted from
   lowest to highest, each with probability 1/60. The value function is
   v(x) = x^0.88 for x >= 0 and v(x) = -2.25 * (-x)^0.88 for x < 0. The weighting
   functions are w+(p) = p^0.61 / (p^0.61 + (1-p)^0.61)^(1/0.61) for gains and
   w-(p) = p^0.69 / (p^0.69 + (1-p)^0.69)^(1/0.69) for losses. The i-th lowest
   loss (i = 1 for the worst) gets decision weight w-(i/60) - w-((i-1)/60). The
   i-th highest gain (i = 1 for the best) gets w+(i/60) - w+((i-1)/60). The value
   TK is the sum of decision weight times v(return), with returns in decimal
   units.
4. Sort the nine currencies by TK. The low portfolio is the two currencies with
   the lowest TK and the high portfolio is the two with the highest TK.
5. Buy the low-TK portfolio and sell the high-TK portfolio, equally weighted
   within each side. Each low-TK currency gets +50% of NAV in the foreign currency
   and each high-TK currency -50% (gross exposure 200%). For USD_XXX pairs the
   sign of the pair weight is reversed. The other five currencies get zero weight.
6. Hold the positions for one month, then recompute TK and rebalance at the next
   month-end.

Implementation notes
* Month-end values are the last non-missing price of each calendar month in the
  window; the decision date's close is the current month's value. (On the
  engine's forced initial decision, which is usually not a month-end, the latest
  close stands in for the current month-end.)
* A zero return has v = 0 and is counted with the gains.
* Exact TK ties are broken by the order of the instrument list.
* A currency without 61 month-end values is left out of the ranking. If fewer
  than five currencies qualify, everything is held in cash.
* Interest differentials are not in the signal; the engine pays the carry on the
  positions held.
* lookback = 1350 weekday sessions always contains at least 61 calendar months.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_MONTHS = 60
ALPHA = 0.88
LOSS_AVERSION = 2.25
GAMMA_GAIN = 0.61
GAMMA_LOSS = 0.69
PER_SIDE = 2
MIN_CURRENCIES = 5
LEG_WEIGHT = 0.50


def probability_weight(p: np.ndarray, gamma: float) -> np.ndarray:
    """Tversky-Kahneman probability weighting function."""
    return p ** gamma / (p ** gamma + (1.0 - p) ** gamma) ** (1.0 / gamma)


def prospect_value(returns: np.ndarray) -> float:
    """TK value of equally likely returns (rule 3)."""
    ordered = np.sort(returns)
    grid = np.arange(len(ordered) + 1) / len(ordered)
    # Losses are ranked from the worst up, gains from the best down.
    loss_weights = np.diff(probability_weight(grid, GAMMA_LOSS))
    gain_weights = np.diff(probability_weight(grid, GAMMA_GAIN))[::-1]
    size = np.abs(ordered) ** ALPHA
    value = np.where(ordered >= 0.0, size, -LOSS_AVERSION * size)
    decision = np.where(ordered >= 0.0, gain_weights, loss_weights)
    return float(np.sum(decision * value))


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
    lookback = 1350

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last().iloc[-(RETURN_MONTHS + 1):]

        values: dict[str, float] = {}
        for pair in self.universe:
            price = month_end[pair].to_numpy(dtype=float)
            if len(price) < RETURN_MONTHS + 1 or not np.all(np.isfinite(price) & (price > 0.0)):
                continue
            spot = 1.0 / price if pair.startswith("USD_") else price
            values[pair] = prospect_value(spot[1:] / spot[:-1] - 1.0)

        target = {pair: 0.0 for pair in self.universe}
        if len(values) < MIN_CURRENCIES:
            return target

        # Stable sort: ties keep the order of the instrument list.
        ranked = sorted(values, key=lambda pair: values[pair])
        for pair in ranked[:PER_SIDE]:  # buy the foreign currency
            target[pair] = -LEG_WEIGHT if pair.startswith("USD_") else LEG_WEIGHT
        for pair in ranked[-PER_SIDE:]:  # sell the foreign currency
            target[pair] = LEG_WEIGHT if pair.startswith("USD_") else -LEG_WEIGHT
        return target
