"""Coskewness long-short in S&P 500 stocks.

Paper: Harvey, C. R. and Siddique, A. R. (2000), "Conditional Skewness in Asset
Pricing Tests", The Journal of Finance 55(3), 1263-1295.
doi:10.1111/0022-1082.00247

Rules (meta.json "rules"):
1. Rebalance at the last session of each month.
2. Universe: the S&P 500 members on the decision date. SPY is the market proxy
   and always has weight 0.
3. Take the adjusted close of the last session of each month for the last 24
   month-ends, including the decision date, and compute 23 simple monthly
   returns for each member and for SPY. The risk-free rate is ignored.
4. A stock is eligible only if it has a valid price at all 24 month-ends.
5. For each eligible stock, run an OLS regression with intercept of its 23
   monthly returns on SPY's 23 monthly returns and keep the residuals e_i. Let
   e_m be SPY's monthly returns minus their 23-month mean.
6. Coskewness = mean(e_i * e_m^2) / ( sqrt(mean(e_i^2)) * mean(e_m^2) ), with
   all means taken over the 23 months.
7. Rank the eligible stocks by coskewness. The long leg is the 30% with the
   lowest (most negative) values and the short leg is the 30% with the highest
   values. The number of stocks in each leg is floor(0.3 * number of eligible
   stocks).
8. Long leg: equal weights summing to +100% of NAV. Short leg: equal weights
   summing to -100% of NAV. All other stocks have weight 0, so gross exposure is
   200% and net exposure is zero.
9. If fewer than 50 stocks are eligible, hold no positions.

Implementation notes
* A month-end close is the close on the last session of each calendar month in
  the window, with no forward fill. The decision date's row counts as the latest
  month-end (this also covers the engine's forced initial decision, which is not
  a true month-end).
* lookback = 490 sessions reaches back over at least 24 month-ends and stays
  within the index price history.
* Stocks with zero residual variance (up to rounding) are not eligible.
* Ties in coskewness are broken by ticker (stable sort of alphabetical columns).
* No positions if there are fewer than 24 month-ends, or if SPY lacks a price at
  any of them or has zero return variance.
* Each leg is sized a negligible 1e-12 below 100% so that floating-point
  rounding cannot push gross exposure above the 200% limit.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
MONTH_ENDS = 24
LEG_TENTHS = 3
MIN_ELIGIBLE = 50
LEG_GROSS = 1.0 - 1e-12
ZERO_VARIANCE = 1e-20


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 490

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_end = prices.loc[~months.duplicated(keep="last")].iloc[-MONTH_ENDS:]
        if len(month_end) < MONTH_ENDS or MARKET not in month_end.columns:
            return {}

        market_prices = month_end[MARKET].to_numpy(dtype=float)
        if not np.all(np.isfinite(market_prices) & (market_prices > 0.0)):
            return {}

        stocks = sorted(t for t in month_end.columns if t != MARKET)
        window = month_end[stocks]
        valid = (window.notna() & (window > 0.0)).all(axis=0)
        names = [t for t in stocks if valid[t]]
        if len(names) < MIN_ELIGIBLE:
            return {}

        closes = window[names].to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0
        market = market_prices[1:] / market_prices[:-1] - 1.0

        e_m = market - market.mean()
        market_var = float(np.mean(e_m ** 2))
        if market_var <= ZERO_VARIANCE:
            return {}

        # OLS with intercept: residuals are the demeaned returns less beta * e_m.
        demeaned = returns - returns.mean(axis=0)
        beta = (e_m @ demeaned) / (e_m @ e_m)
        residuals = demeaned - np.outer(e_m, beta)
        residual_var = np.mean(residuals ** 2, axis=0)

        usable = residual_var > ZERO_VARIANCE
        eligible = [t for t, ok in zip(names, usable) if ok]
        if len(eligible) < MIN_ELIGIBLE:
            return {}

        co_moment = np.mean(residuals[:, usable] * (e_m ** 2)[:, None], axis=0)
        coskew = co_moment / (np.sqrt(residual_var[usable]) * market_var)

        order = np.argsort(coskew, kind="stable")
        leg_size = (LEG_TENTHS * len(eligible)) // 10
        weight = LEG_GROSS / leg_size

        target = {eligible[i]: float(weight) for i in order[:leg_size]}
        target.update({eligible[i]: float(-weight) for i in order[-leg_size:]})
        return target
