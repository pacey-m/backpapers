"""Value and momentum in commodity futures.

Paper: Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and
Momentum Everywhere", The Journal of Finance 68(3), 929-985. doi:10.1111/jofi.12021

Rules (meta.json "rules"):
1. Universe: the 21 listed commodity futures, using the front contract's
   back-adjusted daily settlement prices, so that price ratios are real futures
   returns.
2. Decide on the last session of each month and hold the weights until the next
   month-end. Month-end prices are each market's last close in each calendar month.
3. Momentum signal for each market: the cumulative return from the month-end 12
   months before the decision month-end to the month-end 1 month before it (the
   latest month is skipped).
4. Value signal for each market: the month-end price 32 months before the decision
   month-end divided by the current month-end price, so that a larger long-term
   fall means a cheaper market. The paper looks back five years; 32 months is the
   longest window we use because of the engine's history limit (our choice).
5. For each signal separately, rank the markets that have the required prices
   (rank 1 for the lowest signal, ties get the average rank). Each market's raw
   weight is its rank minus the average rank, so higher signals are bought and
   lower ones sold.
6. Scale each signal's weights so that the long positions sum to +1.0 and the
   short positions to -1.0 of NAV.
7. Final weight of each market = 0.5 times its value weight plus 0.5 times its
   momentum weight (a market missing from one factor gets zero from that factor).
   Gross notional exposure is therefore at most 2, with zero net exposure.

Implementation notes
* The decision date's close is the last row, so it is the current month-end m.
  (At the engine's forced initial decision, which need not be a month-end, the
  latest close stands in for it.)
* Momentum is P[m-1] / P[m-12] - 1 and value is P[m-32] / P[m]. Only price ratios
  are used.
* A signal is missing for a market if either of its prices is missing, zero or
  negative.
* lookback = 700 sessions reaches the month-end 32 months back. The extraction
  notes suggest a shorter value window (at least 24 months) for a short history
  and a minimum of 4 markets per factor. Neither is in the rules, so neither is
  applied: a signal without the required prices is missing.
* A factor is zero when its ranks cannot separate long from short positions
  (fewer than two eligible markets, or all signals tied).
* The combined weights are not rescaled after the two factors are netted.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_START = 12
MOMENTUM_SKIP = 1
VALUE_MONTHS = 32
FACTOR_SHARE = 0.5


def _factor_weights(signal: pd.Series) -> pd.Series:
    """Rank weights with longs summing to +1 and shorts to -1; 0 if missing."""
    ranks = signal.dropna().rank(method="average")
    raw = ranks - ranks.mean()
    long_sum = float(raw[raw > 0].sum())
    if long_sum <= 0.0:
        return pd.Series(0.0, index=signal.index)
    return (raw / long_sum).reindex(signal.index, fill_value=0.0)


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZM=F", "ZL=F", "ZW=F",
        "LE=F", "GF=F", "HE=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        month_end = month_end.where(month_end > 0.0)
        missing = pd.Series(float("nan"), index=month_end.columns)

        momentum = missing
        if len(month_end) > MOMENTUM_START:
            recent = month_end.iloc[-1 - MOMENTUM_SKIP]
            start = month_end.iloc[-1 - MOMENTUM_START]
            momentum = recent / start - 1.0

        value = missing
        if len(month_end) > VALUE_MONTHS:
            value = month_end.iloc[-1 - VALUE_MONTHS] / month_end.iloc[-1]

        combined = (FACTOR_SHARE * _factor_weights(value)
                    + FACTOR_SHARE * _factor_weights(momentum))
        return {t: float(combined[t]) for t in self.universe}
