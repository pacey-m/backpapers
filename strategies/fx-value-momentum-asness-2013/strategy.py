"""G10 currency value and momentum blend.

Paper: Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and
Momentum Everywhere", The Journal of Finance. doi:10.1111/jofi.12021

Rules (meta.json "rules"):
1. Universe: ten currencies (USD, EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK, SEK).
   Each currency's price is its value in US dollars: the pair's close for
   EUR_USD, GBP_USD, AUD_USD and NZD_USD; 1 divided by the pair's close for
   USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK; and a constant 1 for USD.
2. Decide on the last session of each month. Month-end prices are the last
   available close in each calendar month, with month t being the decision
   date's month.
3. Momentum signal for each currency: price at month-end t-1 divided by price at
   month-end t-12, minus 1 (the past 12 months, skipping the most recent one).
   USD has a signal of 0.
4. Value signal for each currency: the natural log of (the simple average of the
   seven month-end prices from t-30 to t-24 inclusive, divided by the price at
   month-end t). A higher value means the currency is cheaper than it was about
   two to two and a half years ago. USD has a signal of 0.
5. For each signal separately, rank the ten currencies in ascending order (rank
   1 = lowest signal, rank 10 = highest; ties get the average rank). Each
   currency's weight is (rank - 5.5) / 12.5, so the longs sum to +1 and the
   shorts to -1 when there are no ties.
6. The combined currency weight is 0.5 times the value weight plus 0.5 times the
   momentum weight.
7. Trade the nine pairs. For XXX_USD pairs the pair weight equals the weight of
   currency XXX. For USD_XXX pairs the pair weight is minus the weight of
   currency XXX. The USD weight is not traded, as it is the other side of the
   nine pair positions.
8. No further volatility scaling or leverage. Hold until the next month-end. If
   any of the nine pairs lacks the 31 month-ends needed (t-30 to t), hold no
   positions.

Implementation notes
* The decision date's close is the last row, so it is month t. (The engine's one
  forced initial decision is not a month-end; there the latest close stands in
  for it.)
* Both signals use spot rates only; ctx.carry is not used in the signals.
* lookback = 700 weekdays (about 32 months) covers the 31 month-ends needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS_NEEDED = 31            # month-ends t-30 to t
MOMENTUM_LONG = 12            # momentum runs from month-end t-12 ...
MOMENTUM_SKIP = 1             # ... to month-end t-1
VALUE_FAR = 30                # value averages month-ends t-30 ...
VALUE_NEAR = 24               # ... to t-24 inclusive
RANK_CENTRE = 5.5
RANK_SCALE = 12.5
VALUE_SHARE = 0.5
MOMENTUM_SHARE = 0.5


def rank_weights(signal: pd.Series) -> pd.Series:
    return (signal.rank(method="average") - RANK_CENTRE) / RANK_SCALE


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices[self.universe].groupby(prices.index.to_period("M")).last()
        if len(month_end) < MONTHS_NEEDED:
            return {}
        window = month_end.iloc[-MONTHS_NEEDED:]
        if window.isna().any().any():
            return {}

        # Value of each currency in US dollars, keyed by pair; USD is constant.
        in_usd = pd.DataFrame({
            pair: 1.0 / window[pair] if pair.startswith("USD_") else window[pair]
            for pair in self.universe
        })
        in_usd["USD"] = 1.0

        momentum = (
            in_usd.iloc[-1 - MOMENTUM_SKIP] / in_usd.iloc[-1 - MOMENTUM_LONG] - 1.0
        )
        past = in_usd.iloc[-1 - VALUE_FAR:-VALUE_NEAR].mean()
        value = np.log(past / in_usd.iloc[-1])

        combined = (
            VALUE_SHARE * rank_weights(value)
            + MOMENTUM_SHARE * rank_weights(momentum)
        )
        return {
            pair: float(-combined[pair] if pair.startswith("USD_") else combined[pair])
            for pair in self.universe
        }
