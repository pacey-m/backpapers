"""Daily inverse-variance weighting across five asset sleeves.

Paper: Ramanathan, A. (2026), "From Descriptive Atlas to Tradeable Signal: An
Out-of-Sample Test of the Multi-Asset Conditional Exceedance Framework as a
Portfolio Tilt Strategy", Zenodo. doi:10.5281/zenodo.20807268

Rules (meta.json "rules"):
1. The portfolio has five sleeves: SPY (equities), GLD (gold), TLT (bonds), GBTC
   (crypto) and UUP (FX). It is long only, and no signal tilt is applied.
2. Each session, compute every fund's daily return from adjusted closes
   (close_t / close_t-1 - 1; using simple returns is our choice).
3. Each fund's variance is an exponentially weighted average of squared daily
   returns with decay 0.94 and zero mean: variance_t = 0.94 x variance_t-1 +
   0.06 x return_t squared. The recursion runs over all history available up to
   and including the decision date, starting from the first squared return (the
   starting value is our choice).
4. Each fund's raw weight is 1 / variance, and the five raw weights are rescaled
   to sum to 100%.
5. Each rescaled weight is then limited to the range 0% to 50%, and the five are
   rescaled once more to sum to 100%. The second rescaling can leave a weight
   above 50%, and no further limit is applied.
6. Weights are recomputed and rebalanced every session, using only returns up to
   the decision date, and traded after it.

Implementation notes
* expanding = True, so the recursion starts at the first session on which all
  five funds are priced and runs to the decision date. No state is kept.
* ewm(alpha=0.06, adjust=False) is exactly the recursion of rule 3, seeded with
  the first squared return. Returns are not demeaned.
* lookback = 100 sessions is only the least history for the first decision (by
  then the starting value has almost no weight).
* If any return is missing or any variance is zero, nothing is traded.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

DECAY = 0.94
MIN_WEIGHT = 0.0
MAX_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = ["SPY", "GLD", "TLT", "GBTC", "UUP"]
    rebalance = "D"
    lookback = 100
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[self.universe]
        returns = (closes / closes.shift(1) - 1.0).iloc[1:]
        if returns.empty or not np.isfinite(returns.to_numpy()).all():
            return None

        variance = (returns ** 2).ewm(alpha=1.0 - DECAY, adjust=False).mean().iloc[-1]
        if not (variance > 0.0).all():
            return None

        raw = 1.0 / variance
        scaled = raw / raw.sum()
        clipped = scaled.clip(lower=MIN_WEIGHT, upper=MAX_WEIGHT)
        final = clipped / clipped.sum()
        return {ticker: float(final[ticker]) for ticker in self.universe}
