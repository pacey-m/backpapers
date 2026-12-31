"""Low minus High CAPM idiosyncratic volatility (Ivc1).

Paper: Han, M., Lee, D.-H. and Kang, H.-G. (2020), "Market anomalies in the
Korean stock market", Journal of Derivatives and Quantitative Studies 28(2),
3-50. doi:10.1108/jdqs-03-2020-0004

Rules (meta.json "rules"):
1. Universe: on each decision date (the last session of each month), take the
   stocks that are S&P 500 members on that date. SPY serves only as the market
   proxy and always has weight 0.
2. For each stock, take the daily close-to-close returns dated within the
   calendar month that ends on the decision date (the first of them uses the
   previous month's last close). Regress them by ordinary least squares, with an
   intercept, on SPY's returns for the same days (CAPM). Ivc is the standard
   deviation of the residuals (sample standard deviation, ddof=1, our choice).
   Raw returns are used in place of excess returns (our choice).
3. A stock is eligible only if it has at least 15 valid daily returns in that
   month.
4. At each month-end, sort all eligible stocks by Ivc into ten groups of equal
   size, with breakpoints taken from all eligible stocks (our choice).
5. Go long the lowest-Ivc decile and short the highest-Ivc decile,
   equal-weighted within each leg: the long weights sum to +1.0 and the short
   weights to -1.0. All other stocks have weight 0.
6. Hold the portfolio for one month and re-form it completely at the next
   month-end. There are no overlapping portfolios, filters, stops or volatility
   scaling.

Implementation notes
* A return is valid when both closes exist (no forward-filling). Each stock is
  regressed on the days where both its return and SPY's return are valid.
* Each decile holds floor(N / 10) of the N eligible stocks. Stocks are sorted by
  Ivc with ties broken by ticker. With fewer than 10 eligible stocks, nothing is
  held.
* The engine's one forced initial decision, two sessions before the reporting
  start, is not a month-end; there the returns of its calendar month up to the
  decision date are used.
* lookback = 30 sessions covers a full month plus the previous month's last close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
MIN_RETURNS = 15
N_GROUPS = 10
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices / prices.shift(1) - 1.0
        in_month = (returns.index.year == ctx.date.year) & (returns.index.month == ctx.date.month)
        month = returns.loc[in_month]

        # Sorted by ticker so that the stable sort below breaks ties by ticker.
        stocks = sorted(t for t in prices.columns if t != MARKET)
        y = month[stocks].to_numpy(dtype=float)
        x = month[MARKET].to_numpy(dtype=float)[:, None]
        valid = np.isfinite(y) & np.isfinite(x)
        count = valid.sum(axis=0)

        eligible = count >= MIN_RETURNS
        names = [t for t, ok in zip(stocks, eligible) if ok]
        size = len(names) // N_GROUPS
        if size == 0:
            return {MARKET: 0.0}

        y = y[:, eligible]
        valid = valid[:, eligible]
        count = count[eligible]

        # OLS with an intercept, one regression per column over its valid days.
        x_valid = np.where(valid, x, 0.0)
        y_valid = np.where(valid, y, 0.0)
        dx = np.where(valid, x_valid - x_valid.sum(axis=0) / count, 0.0)
        dy = np.where(valid, y_valid - y_valid.sum(axis=0) / count, 0.0)
        sxx = (dx ** 2).sum(axis=0)
        sxy = (dx * dy).sum(axis=0)
        beta = np.divide(sxy, sxx, out=np.zeros_like(sxy), where=sxx > 0.0)
        residuals = dy - beta * dx
        ivc = np.sqrt((residuals ** 2).sum(axis=0) / (count - 1))

        ranked = pd.Series(ivc, index=names).sort_values(kind="stable")
        target = {MARKET: 0.0}
        for ticker in ranked.index[:size]:
            target[ticker] = LEG_WEIGHT / size
        for ticker in ranked.index[-size:]:
            target[ticker] = -LEG_WEIGHT / size
        return target
