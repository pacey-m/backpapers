"""Low idiosyncratic volatility in commodity futures.

Paper: Ang, A., Hodrick, R. J., Xing, Y. and Zhang, X. (2006), "The
Cross-Section of Volatility and Expected Returns", The Journal of Finance
61(1), 259-299. doi:10.3386/w10852
(The paper studies US stocks; applying it to commodity futures is an extension.)

Rules (meta.json "rules"):
1. Universe: the 19 commodity futures CL=F, NG=F, RB=F, HO=F, GC=F, SI=F,
   HG=F, PL=F, ZC=F, ZS=F, ZW=F, ZM=F, ZL=F, LE=F, HE=F, KT=F, YO=F, CJ=F and
   TT=F.
2. Decide on the last session of each month. Compute each market's simple daily
   returns from its back-adjusted closes, without filling missing prices forward.
3. The estimation window is the daily returns dated within the calendar month
   that ends on the decision date. The first return of the month is measured
   from the last close of the previous month.
4. The common factor on each day of the window is the equal-weighted average of
   the returns of all 19 markets that have a return that day (each market is
   included in the average it is regressed on).
5. A market is eligible if it has at least 15 daily returns in the window. For
   each eligible market, run an ordinary least squares regression of its daily
   returns on an intercept and the common factor, using the days on which it has
   a return.
6. Idiosyncratic volatility is the standard deviation of the regression
   residuals.
7. Rank the eligible markets by idiosyncratic volatility. Let k be the number of
   eligible markets divided by 3, rounded down (6 when all 19 are eligible).
8. Go long the k markets with the lowest idiosyncratic volatility, each with
   weight +0.5/k, and short the k markets with the highest, each with weight
   -0.5/k. All other markets have weight 0.
9. Total notional is 50% long and 50% short of NAV. Hold until the next
   month-end. If fewer than 9 markets are eligible, hold no positions.

Implementation notes
* Returns are computed on the whole price window before the month is selected,
  so the month's first return uses the previous month's last close. A missing
  price leaves no return for that day and the next.
* A non-finite return (from a zero price) is treated as missing.
* The residual standard deviation uses ddof=1.
* Ties in idiosyncratic volatility are broken by the order of ``universe``.
* The engine's one forced initial decision is not a month-end; there the window
  is the month to date, with the same 15-return minimum.
* lookback = 40 sessions covers a full month plus the previous month's last close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_RETURNS = 15
MIN_MARKETS = 9
GROUPS = 3
LEG_NOTIONAL = 0.5


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices[self.universe].pct_change(fill_method=None)
        returns = returns.where(np.isfinite(returns))
        in_month = (returns.index.year == ctx.date.year) & (returns.index.month == ctx.date.month)
        window = returns.loc[in_month]
        factor = window.mean(axis=1)

        idio_vol: dict[str, float] = {}
        for ticker in self.universe:
            own = window[ticker].dropna()
            if len(own) < MIN_RETURNS:
                continue
            y = own.to_numpy(dtype=float)
            x = np.column_stack([np.ones(len(y)), factor.loc[own.index].to_numpy(dtype=float)])
            coef = np.linalg.lstsq(x, y, rcond=None)[0]
            idio_vol[ticker] = float(np.std(y - x @ coef, ddof=1))

        target = {ticker: 0.0 for ticker in self.universe}
        if len(idio_vol) < MIN_MARKETS:
            return target

        ranked = sorted(idio_vol, key=idio_vol.get)
        k = len(ranked) // GROUPS
        for ticker in ranked[:k]:
            target[ticker] = LEG_NOTIONAL / k
        for ticker in ranked[-k:]:
            target[ticker] = -LEG_NOTIONAL / k
        return target
