"""Coskewness premium in commodity futures.

Paper: Harvey, C. R. and Siddique, A. R. (2000), "Conditional Skewness in Asset
Pricing Tests", The Journal of Finance 55(3), 1263-1295.
doi:10.1111/0022-1082.00247
(The paper studies US stocks; sorting commodity futures is an extension.)

Rules (meta.json "rules"):
1. Decide on the last session of each month. Trade only the 23 commodity
   futures. ES=F is the market signal and always has weight 0.
2. For every future and for ES=F, take the closing price on the last session of
   each month, using the latest 31 month-ends including the decision date.
   Compute the 30 simple monthly returns between them. Futures returns are
   treated as excess returns, so no risk-free rate is subtracted.
3. A commodity is eligible only if it has a price at all 31 month-ends.
4. For each eligible commodity, regress its 30 monthly returns on the 30 ES=F
   monthly returns by ordinary least squares with an intercept, and keep the
   residuals e.
5. Let m be the ES=F monthly returns minus their 30-month mean.
   Coskewness = mean(e * m^2) / (sqrt(mean(e^2)) * mean(m^2)), with every mean
   taken over the 30 months.
6. Rank the eligible commodities by coskewness, lowest first. Let N be the
   number eligible and k = floor(N / 3).
7. Go long the k commodities with the lowest (most negative) coskewness, each at
   weight +0.5 / k.
8. Go short the k commodities with the highest (most positive) coskewness, each
   at weight -0.5 / k.
9. All other commodities get weight 0. Long exposure is 50% of NAV, short
   exposure is 50% and gross exposure is 100%.
10. If fewer than 6 commodities are eligible, or ES=F lacks any of the 31
    month-end prices, hold no positions.

Implementation notes
* A month-end price is the last available close in each calendar month of the
  window. A month with no price at all is not forward-filled, so it makes the
  ticker ineligible.
* The decision date's close is the latest month-end. (At the engine's one forced
  initial decision, which is not a month-end, the latest close stands in.)
* A commodity with zero residual variance has no defined coskewness and is
  skipped (it does not count towards N).
* Ties in coskewness are broken by the order of the instrument list.
* Prices are back-adjusted, so only price ratios (returns) are used.
* lookback = 660 sessions (about 31.4 months) always contains the 31 month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COMMODITIES = [
    "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
    "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
    "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
    "LE=F", "HE=F", "GF=F",
    "KT=F", "YO=F", "CJ=F", "TT=F",
]
MARKET = "ES=F"
MONTH_ENDS = 31
MIN_ELIGIBLE = 6
SIDE_EXPOSURE = 0.5


class Strategy(BaseStrategy):
    universe = [*COMMODITIES, MARKET]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last().iloc[-MONTH_ENDS:]
        if len(month_end) < MONTH_ENDS:
            return target
        returns = (month_end / month_end.shift(1) - 1.0).iloc[1:]
        complete = month_end.notna().all()

        market = returns[MARKET].to_numpy(dtype=float)
        if not complete[MARKET] or not np.isfinite(market).all():
            return target
        m = market - market.mean()
        market_var = float(np.mean(m ** 2))
        if market_var <= 0.0:
            return target

        coskew: dict[str, float] = {}
        for ticker in COMMODITIES:
            y = returns[ticker].to_numpy(dtype=float)
            if not complete[ticker] or not np.isfinite(y).all():
                continue
            y_demeaned = y - y.mean()
            beta = float(np.mean(m * y_demeaned)) / market_var
            residual = y_demeaned - beta * m
            residual_var = float(np.mean(residual ** 2))
            if residual_var <= 0.0:
                continue
            coskew[ticker] = float(np.mean(residual * m ** 2)) / (
                float(np.sqrt(residual_var)) * market_var
            )

        if len(coskew) < MIN_ELIGIBLE:
            return target

        # sorted() is stable, so ties keep the instrument-list order.
        ranked = sorted(coskew, key=lambda t: coskew[t])
        k = len(ranked) // 3
        for ticker in ranked[:k]:
            target[ticker] = SIDE_EXPOSURE / k
        for ticker in ranked[-k:]:
            target[ticker] = -SIDE_EXPOSURE / k
        return target
