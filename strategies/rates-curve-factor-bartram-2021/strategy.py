"""Rates curve (quality) factor: long 5-year vs short 30-year Treasury futures.

Paper: Bartram, S. M., Lohre, H., Pope, P. F. and Ranganathan, A. (2021),
"Navigating the Factor Zoo Around the World: An Institutional Investor
Perspective", Journal of Business Economics 91, 655-703.
doi:10.1007/s11573-021-01035-y

Rules (meta.json "rules"):
1. At each month-end decision, compute the daily returns of ZF=F and ZB=F over
   the last 60 sessions and the standard deviation of each.
2. Set the ZF=F weight to +1.0 (long).
3. Set the ZB=F weight to -(vol_ZF / vol_ZB), a short sized to roughly match the
   volatility, and hence the duration risk, of the long leg. Cap the short at -1.0.
4. Hold the weights until the next month-end. There is no stop and no other
   filter; the position is always on.
5. Gross exposure is therefore at most 2, and there is no cash leg.

Implementation notes
* Futures prices are back-adjusted, so only daily returns (pct_change) are used,
  never price levels.
* The standard deviation is the sample standard deviation (pandas default,
  ddof=1) of the last 60 daily returns; it needs 61 closes. lookback = 80 leaves
  a margin.
* If fewer than 60 valid returns are available for either contract, or either
  volatility is zero or not finite, the strategy skips trading (returns None,
  keeping any current position).
* The engine's forced first decision is not a month-end; the same rule is
  applied there.
* The position is net long duration (ZF short is at most matched by volatility),
  so it is not market neutral.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG = "ZF=F"
SHORT = "ZB=F"
VOL_WINDOW = 60
LONG_WEIGHT = 1.0
MAX_SHORT = 1.0


class Strategy(BaseStrategy):
    universe = ["ZF=F", "ZB=F"]
    rebalance = "M"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        returns = prices[[LONG, SHORT]].pct_change().iloc[-VOL_WINDOW:]
        if len(returns) < VOL_WINDOW or returns.isna().any().any():
            return None
        vol_long = float(returns[LONG].std())
        vol_short = float(returns[SHORT].std())
        if not (math.isfinite(vol_long) and math.isfinite(vol_short)):
            return None
        if vol_long <= 0.0 or vol_short <= 0.0:
            return None
        short_size = min(vol_long / vol_short, MAX_SHORT)
        return {LONG: LONG_WEIGHT, SHORT: -float(short_size)}
