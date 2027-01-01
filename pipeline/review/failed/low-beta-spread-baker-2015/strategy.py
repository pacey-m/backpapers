"""Low-beta minus high-beta stock spread (low risk anomaly).

Paper: Baker, M. P. and Wurgler, J. A. (2015), "Do Strict Capital Requirements
Raise the Cost of Capital? Bank Regulation, Capital Structure, and the Low-Risk
Anomaly", American Economic Review. doi:10.1257/aer.p20151092

Rules (meta.json "rules"):
1. Universe: at each month-end, the members of the S&P 500 on that date that
   have a close on that date and at least 24 valid monthly returns in the
   estimation window. VTI stands for the market and ^IRX for the riskless rate;
   neither is ever held.
2. Beta: take month-end adjusted closes (last session of each month) and form
   simple monthly returns. Subtract from each stock return and from the VTI
   return the monthly riskless rate, equal to the ^IRX close at the previous
   month-end divided by 100 and by 12 (our choice of rate series). For each
   stock, regress its excess return on the market excess return by ordinary
   least squares with an intercept, using the trailing months available up to 60
   (at least 24). The slope is the beta. The engine's history limits the window
   to about 32 months.
3. Sort: on the last session of each month, rank the eligible stocks by this
   beta. The low-beta group is the bottom 30% and the high-beta group is the top
   30%. The middle 40% is not held.
4. Portfolio: hold the low-beta group long, equally weighted with a total of
   +100% of NAV, and the high-beta group short, equally weighted with a total of
   -100% of NAV (equal weights because market values are not available).
   Rebalance to these weights every month. There is no index hedge, beta
   scaling, filter or stop, so the portfolio is dollar-neutral but has negative
   market beta.

Implementation notes
* lookback = 700 sessions gives about 32 monthly returns (rule 2). This is more
  than the roughly 500 sessions the contract suggests for index universes, but
  500 rows never contain the 25 month-ends needed for 24 returns. Early
  decisions without enough history hold nothing.
* A month-end close is the close on the last session of the month in the window.
  Nothing is forward filled for stocks or VTI, so a return needs both month-end
  closes. A missing ^IRX value takes its last earlier value.
* On a decision date that is not a month-end (the engine's forced first
  decision), the unfinished month is left out of the regression.
* Each side holds round(0.3 * N) of the N eligible stocks. Ties in beta are
  broken by ticker name.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "VTI"
RATE = "^IRX"
MIN_RETURNS = 24
MAX_RETURNS = 60
SIDE_FRACTION = 0.30
SIDE_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500", "VTI", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        stocks = [t for t in prices.columns if t not in (MARKET, RATE)]

        last_of_month = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = prices.loc[last_of_month]
        rate = prices[RATE].ffill().loc[last_of_month]
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]
            rate = rate.iloc[:-1]

        closes = month_end[stocks + [MARKET]]
        returns = (closes / closes.shift(1) - 1.0).iloc[1:].iloc[-MAX_RETURNS:]
        riskless = (rate.shift(1) / 100.0 / 12.0).iloc[1:].iloc[-MAX_RETURNS:]
        excess = returns.sub(riskless, axis=0)

        # OLS slope with an intercept, stock by stock, over the paired months.
        y = excess[stocks].to_numpy(dtype=float)
        x = excess[MARKET].to_numpy(dtype=float)[:, None]
        valid = np.isfinite(y) & np.isfinite(x)
        count = valid.sum(axis=0)
        divisor = np.maximum(count, 1)
        x_mean = np.where(valid, x, 0.0).sum(axis=0) / divisor
        y_mean = np.where(valid, y, 0.0).sum(axis=0) / divisor
        dx = np.where(valid, x - x_mean, 0.0)
        dy = np.where(valid, y - y_mean, 0.0)
        sxx = (dx ** 2).sum(axis=0)
        sxy = (dx * dy).sum(axis=0)

        has_close = prices[stocks].iloc[-1].notna().to_numpy()
        eligible = has_close & (count >= MIN_RETURNS) & (sxx > 0.0)
        names = [t for t, ok in zip(stocks, eligible) if ok]
        beta = pd.Series(sxy[eligible] / sxx[eligible], index=names, dtype=float)

        side = int(round(SIDE_FRACTION * len(beta)))
        if side == 0:
            return {}

        ranked = beta.sort_index().sort_values(kind="stable")
        weight = SIDE_GROSS / side
        target = {t: float(weight) for t in ranked.index[:side]}
        target.update({t: float(-weight) for t in ranked.index[-side:]})
        return target
