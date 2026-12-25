"""Oil volatility timing of commodity-currency futures.

Paper: Alsubaiei, B. J., Calice, G. and Vivian, A. J. (2023), "How does oil
market volatility impact mutual fund performance?", International Review of
Economics & Finance. doi:10.1016/j.iref.2023.08.023
(The currency futures trading rule is an extension; the paper does not test it.)

Rules (meta.json "rules"):
1. Decide on the last session of each month; trade at the next session's close.
2. Compute daily simple returns of CL=F (front-month WTI crude, back-adjusted)
   from its daily closes.
3. For each calendar month, realised volatility is the sample standard deviation
   (ddof = 1) of the CL=F daily returns dated in that month, multiplied by the
   square root of 252. The month ending on the decision date is the latest month.
4. Take the realised volatilities of the latest 24 calendar months, including
   the month just ended, and compute their median.
5. If the latest month's volatility is at or below the median, set the weight of
   6C=F to +0.5 and of 6M=F to +0.5 (long both currencies against the US dollar).
6. If the latest month's volatility is above the median, set the weight of 6C=F
   to -0.5 and of 6M=F to -0.5 (short both).
7. CL=F always has weight 0. Gross exposure is 100% of NAV, and positions are
   reset to these weights every month.
8. If fewer than 24 complete months of CL=F returns are available, hold no
   position.

Implementation notes
* Returns use consecutive non-missing CL=F closes (no forward filling). A return
  is dropped if the current or previous price is not positive.
* The first calendar month of CL=F data in the window may be partial, so it is
  excluded. lookback = 550 sessions always leaves at least 24 later months.
* The engine's one forced initial decision is not a month-end; there the latest
  month is the decision month up to the decision date.
* If the decision month has no volatility estimate, no position is held.
* If 6C=F or 6M=F has no price on the decision date, its weight is 0 and the
  other keeps its 0.5 weight.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "CL=F"
CURRENCIES = ["6C=F", "6M=F"]
VOL_MONTHS = 24
ANNUALISATION = 252
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["6C=F", "6M=F", "CL=F"]
    rebalance = "M"
    lookback = 550

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}

        close = prices[SIGNAL].dropna()
        if close.empty:
            return flat

        previous = close.shift(1)
        valid = (close > 0) & (previous > 0)
        returns = close[valid] / previous[valid] - 1.0
        returns = returns[returns.index.to_period("M") > close.index[0].to_period("M")]

        monthly_vol = (
            returns.groupby(returns.index.to_period("M")).std(ddof=1) * math.sqrt(ANNUALISATION)
        ).dropna()
        if len(monthly_vol) < VOL_MONTHS or monthly_vol.index[-1] != ctx.date.to_period("M"):
            return flat

        recent = monthly_vol.iloc[-VOL_MONTHS:]
        calm = recent.iloc[-1] <= recent.median()
        direction = LEG_WEIGHT if calm else -LEG_WEIGHT

        target = dict(flat)
        for ticker in CURRENCIES:
            if pd.notna(prices[ticker].iloc[-1]):
                target[ticker] = direction
        return target
