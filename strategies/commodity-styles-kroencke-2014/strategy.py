"""Commodity futures style composite: carry, momentum and value.

Paper: Kroencke, T. A., Schindler, F. and Schrimpf, A. (2014), "International
Diversification Benefits with Foreign Exchange Investment Styles", Review of
Finance. doi:10.1093/rof/rft047
(The paper studies foreign exchange; applying the composite to commodity futures
is an extension.)

Rules (meta.json "rules"):
1. The universe is the 23 commodity futures listed in instruments. Decisions are
   made on the last session of each month. All price signals use the
   back-adjusted daily closes of the front contract, sampled at the last session
   of each calendar month; P(t) is the close on the decision date and P(t-k) the
   month-end close k months earlier.
2. Carry signal: the market's annualised roll yield on the decision date (front
   contract against next contract; positive means backwardation). A higher value
   ranks higher.
3. Momentum signal: P(t) / P(t-12) - 1, the return over the past 12 months with
   no month skipped. A higher value ranks higher.
4. Value (long-term reversal) signal: the average of the seven month-end closes
   P(t-30), P(t-29), ..., P(t-24), divided by P(t), minus 1. A higher value (the
   market is cheap against its level of about two to two and a half years
   earlier) ranks higher.
5. For each of the three styles separately, take the markets that have a valid
   signal on the decision date (N markets) and set k = floor(N / 3). Go long the
   k highest-ranked markets with weight +1/k each and short the k lowest-ranked
   with weight -1/k each (100% long and 100% short notional). All other markets
   get zero in that style. If N is below 6, that style has zero weights.
6. The final weight of each market is the simple average of its three style
   weights (each style counts one third). Positions that offset across styles
   net out. No volatility scaling or further leverage is applied, so gross
   notional exposure is at most 200% of NAV.
7. Positions are held until the next month-end rebalance.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window. P(t) is the close in the last row. On the engine's forced first
  decision, which is not a month-end, the same rules apply with that row as P(t)
  and P(t-k) the month-end close k calendar months before its month.
* A signal is invalid, and the market is left out of that style only, if a price
  it needs is missing (including any of the seven value anchor months), if the
  roll yield is missing, or if the result is not finite.
* Ties are broken by the order of the instruments list: among equal signals the
  market listed first ranks higher.
* A style with fewer than 6 valid markets contributes zero; the other styles
  keep their one-third weight (no renormalisation).
* lookback = 700 sessions (about 33 months) covers the 31 monthly observations
  needed for P(t-30).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

INSTRUMENTS = [
    "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
    "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
    "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
    "LE=F", "HE=F", "GF=F",
    "KT=F", "YO=F", "CJ=F", "TT=F",
]
MOMENTUM_MONTHS = 12
VALUE_FAR_MONTHS = 30
VALUE_NEAR_MONTHS = 24
MIN_MARKETS = 6
BUCKETS = 3
STYLES = 3


def _style_weights(signal: pd.Series) -> pd.Series:
    """Top third long and bottom third short, equal weights within each side."""
    weights = pd.Series(0.0, index=signal.index)
    valid = signal[np.isfinite(signal)]
    if len(valid) < MIN_MARKETS:
        return weights
    k = len(valid) // BUCKETS
    # Highest signal first; the stable sort keeps the instruments order on ties.
    ranked = (-valid).sort_values(kind="stable").index
    weights.loc[ranked[:k]] = 1.0 / k
    weights.loc[ranked[-k:]] = -1.0 / k
    return weights


class Strategy(BaseStrategy):
    universe = list(INSTRUMENTS)
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        daily = prices[self.universe]
        month_end = daily.groupby(daily.index.to_period("M")).last()
        close = daily.iloc[-1]

        carry = pd.Series(
            [float(ctx.carry.get(t, np.nan)) for t in self.universe],
            index=self.universe,
        )

        momentum = pd.Series(np.nan, index=self.universe)
        if len(month_end) > MOMENTUM_MONTHS:
            momentum = close / month_end.iloc[-(MOMENTUM_MONTHS + 1)] - 1.0

        value = pd.Series(np.nan, index=self.universe)
        if len(month_end) > VALUE_FAR_MONTHS:
            anchors = month_end.iloc[-(VALUE_FAR_MONTHS + 1):-VALUE_NEAR_MONTHS]
            value = anchors.mean(skipna=False) / close - 1.0

        total = (
            _style_weights(carry)
            + _style_weights(momentum)
            + _style_weights(value)
        ) / STYLES
        return {t: float(total[t]) for t in self.universe}
