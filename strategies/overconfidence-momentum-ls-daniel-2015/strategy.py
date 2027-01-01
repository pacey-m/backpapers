"""Idiosyncratic volatility long-short (IVOL portfolio).

Paper: Daniel, K. and Hirshleifer, D. A. (2015), "Overconfident Investors,
Predictable Returns, and Excessive Trading", Journal of Economic Perspectives
29(4), 61-88. doi:10.1257/jep.29.4.61

Rules (meta.json "rules"):
1. Decide on the last session of each month. The candidates are the S&P 500
   members as of that date. SPY, IWM, IWD and IWF are never candidates and
   always have weight 0.
2. Take the simple daily returns dated within the calendar month that ends on the
   decision date. Following the Ang et al. (2006) three-factor procedure, build
   three daily factor returns from ETFs (our choice of proxies): market = SPY
   return, size = IWM return minus SPY return, value = IWD return minus IWF
   return.
3. For each stock with at least 15 daily returns in that month (our choice),
   regress its daily returns by ordinary least squares on a constant and the
   three factor returns. Its idiosyncratic volatility is the standard deviation
   of the regression residuals.
4. Rank the eligible stocks by idiosyncratic volatility and split them into
   quintiles (the Ang et al. sorting; the paper does not restate it). The long
   side is the lowest-volatility quintile and the short side is the
   highest-volatility quintile, each holding floor(N/5) of the N eligible stocks.
5. Form a zero-investment portfolio with equal weights inside each side (our
   choice). The long stocks total +100% of NAV and the short stocks total -100%,
   so gross exposure is 200%. All other stocks have weight 0.
6. Hold the positions for one month, then recompute and rebalance at the next
   month-end.

Implementation notes
* Returns are not forward-filled. The first return of the month uses the last
  close of the previous month.
* A day counts for a stock only if the stock and all four ETFs have a return.
* "Standard deviation" is the sample standard deviation (ddof=1) of the
  residuals.
* Ties in volatility are broken by ticker name.
* With fewer than 5 eligible stocks, nothing is held.
* The engine's one forced initial decision is not a month-end; there the returns
  of that calendar month up to the decision date are used.
* Each weight is shrunk by a negligible factor so that floating-point rounding
  cannot push gross exposure above 2.
* lookback = 30 sessions covers any calendar month (at most 23 sessions) plus the
  previous month's last close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FACTOR_ETFS = ["SPY", "IWM", "IWD", "IWF"]
MIN_RETURNS = 15
N_GROUPS = 5
SIDE_GROSS = 1.0
ROUNDING_MARGIN = 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "IWM", "IWD", "IWF"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices.pct_change(fill_method=None)
        month = returns.loc[returns.index.to_period("M") == ctx.date.to_period("M")]

        etf = month[FACTOR_ETFS]
        etf = etf.loc[np.isfinite(etf).all(axis=1)]
        if len(etf) < MIN_RETURNS:
            return {}

        factors = np.column_stack([
            np.ones(len(etf)),
            etf["SPY"].to_numpy(),
            (etf["IWM"] - etf["SPY"]).to_numpy(),
            (etf["IWD"] - etf["IWF"]).to_numpy(),
        ])

        stocks = [t for t in prices.columns if t not in FACTOR_ETFS]
        stock_returns = month.loc[etf.index, stocks].to_numpy(dtype=float)

        ranked: list[tuple[float, str]] = []
        for column, ticker in enumerate(stocks):
            y = stock_returns[:, column]
            valid = np.isfinite(y)
            if int(valid.sum()) < MIN_RETURNS:
                continue
            x = factors[valid]
            coef = np.linalg.lstsq(x, y[valid], rcond=None)[0]
            ivol = float(np.std(y[valid] - x @ coef, ddof=1))
            if np.isfinite(ivol):
                ranked.append((ivol, ticker))

        size = len(ranked) // N_GROUPS
        if size == 0:
            return {}

        ranked.sort()
        weight = SIDE_GROSS / size * (1.0 - ROUNDING_MARGIN)
        target = {ticker: weight for _, ticker in ranked[:size]}
        target.update({ticker: -weight for _, ticker in ranked[-size:]})
        return target
