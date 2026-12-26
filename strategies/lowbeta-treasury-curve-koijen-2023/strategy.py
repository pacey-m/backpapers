"""Low-beta Treasury futures spread (2-year vs 30-year).

Paper: Koijen, R. S. J. and Yogo, M. (2023), "Understanding the Ownership
Structure of Corporate Bonds", American Economic Review: Insights.
doi:10.1257/aeri.20210550
(The paper does not specify this trading rule; see meta.json "deviations".)

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using daily closes up to and
   including that date.
2. Compute daily simple returns of the back-adjusted ZT=F, ZF=F, ZN=F and ZB=F
   futures series. Keep the most recent 252 sessions on which all four returns
   are available.
3. The reference basket's daily return is the equal-weighted average of the four
   futures returns on that day.
4. For ZT=F and ZB=F, estimate beta as the covariance of the contract's daily
   returns with the basket's daily returns divided by the variance of the
   basket's returns, over those 252 observations. No shrinkage is applied.
   Floor each beta at 0.05.
5. Set the unscaled position in ZT=F to +1 / beta(ZT) and in ZB=F to
   -1 / beta(ZB), so each leg has a beta of one in absolute value and the spread
   is beta-neutral.
6. If the sum of the absolute values of the two positions is above 2.0, multiply
   both by 2.0 divided by that sum, which keeps them beta-neutral. Never scale
   the positions up.
7. ZF=F and ZN=F always have weight 0.
8. If fewer than 252 common return observations are available, hold no position.

Implementation notes
* Returns are price / previous price - 1 with no forward-filling, so a missing
  price removes that day's return and the next one. Rows with any missing
  return are dropped before taking the last 252.
* Covariance and variance both use the sample estimator (ddof = 1).
* lookback = 300 sessions leaves spare rows in case some returns are missing.
* If the basket variance or a beta cannot be computed, no position is held.
* The engine's one forced initial decision is not a month-end; the same rules
  are applied to the data available on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LEG = "ZT=F"
SHORT_LEG = "ZB=F"
WINDOW = 252
BETA_FLOOR = 0.05
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["ZT=F", "ZF=F", "ZN=F", "ZB=F"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}

        closes = prices[self.universe]
        returns = (closes / closes.shift(1) - 1.0).dropna()
        if len(returns) < WINDOW:
            return flat
        returns = returns.iloc[-WINDOW:]

        basket = returns.mean(axis=1)
        basket_var = float(basket.var(ddof=1))
        if not math.isfinite(basket_var) or basket_var <= 0.0:
            return flat

        beta_long = float(returns[LONG_LEG].cov(basket, ddof=1)) / basket_var
        beta_short = float(returns[SHORT_LEG].cov(basket, ddof=1)) / basket_var
        if not math.isfinite(beta_long) or not math.isfinite(beta_short):
            return flat

        long_size = 1.0 / max(beta_long, BETA_FLOOR)
        short_size = 1.0 / max(beta_short, BETA_FLOOR)
        gross = long_size + short_size
        scale = MAX_GROSS / gross if gross > MAX_GROSS else 1.0

        flat[LONG_LEG] = long_size * scale
        flat[SHORT_LEG] = -short_size * scale
        return flat
