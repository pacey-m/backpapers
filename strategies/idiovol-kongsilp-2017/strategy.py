"""Idiosyncratic volatility long-short in S&P 500 stocks.

Paper: Kongsilp, W. and Mateus, C. (2017), "Volatility risk and stock return
predictability on global financial crises", China Finance Review International.
doi:10.1108/cfri-04-2016-0021

Rules (meta.json "rules"):
1. Rebalance on the last session of each month.
2. Universe: the S&P 500 members on the decision date that have a valid adjusted
   close on each of the last 22 sessions, so that 21 daily returns are
   available. SPY is excluded from the ranking.
3. For each stock, regress its last 21 daily simple returns on SPY's daily simple
   returns over the same sessions, using ordinary least squares with an
   intercept.
4. The stock's idiosyncratic volatility is the sample standard deviation of the
   21 regression residuals.
5. Rank the eligible stocks by idiosyncratic volatility. The number of stocks in
   each leg is one fifth of the eligible count, rounded down.
6. Buy the lowest-volatility fifth in equal weights totalling +50% of NAV.
7. Short the highest-volatility fifth in equal weights totalling -50% of NAV.
8. All other stocks and SPY have zero weight. Positions are held until the next
   month-end rebalance.

Implementation notes
* A "valid" close is one that is present and positive. Missing prices are never
  forward-filled.
* The sample standard deviation uses ddof=1.
* Ties in volatility are broken by ticker name.
* From the extraction step: if fewer than 50 stocks are eligible, hold no
  positions. The same applies if SPY's returns are unavailable or constant, as
  the regression cannot then be run.
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied to the 22 sessions ending on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
PRICE_ROWS = 22
LEG_DIVISOR = 5
LEG_GROSS = 0.50
MIN_ELIGIBLE = 50


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = PRICE_ROWS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-PRICE_ROWS:]
        if len(window) < PRICE_ROWS or MARKET not in window.columns:
            return {}

        valid = (window.notna() & (window > 0.0)).all(axis=0)
        if not valid[MARKET]:
            return {}
        stocks = sorted(t for t in window.columns if t != MARKET and valid[t])
        if len(stocks) < MIN_ELIGIBLE:
            return {}

        stock_px = window[stocks].to_numpy(dtype=float)
        market_px = window[MARKET].to_numpy(dtype=float)
        stock_ret = stock_px[1:] / stock_px[:-1] - 1.0
        market_ret = market_px[1:] / market_px[:-1] - 1.0

        # OLS with an intercept: demeaning both sides removes the intercept.
        x = market_ret - market_ret.mean()
        y = stock_ret - stock_ret.mean(axis=0)
        sum_xx = float((x ** 2).sum())
        if sum_xx <= 0.0:
            return {}
        beta = (x[:, None] * y).sum(axis=0) / sum_xx
        residuals = y - x[:, None] * beta
        ivol = pd.Series(residuals.std(axis=0, ddof=1), index=stocks)

        # ``stocks`` is in ticker order, so a stable sort breaks ties by ticker.
        ranked = ivol.sort_values(kind="stable")
        leg_size = len(ranked) // LEG_DIVISOR
        leg_weight = LEG_GROSS / leg_size

        target = {t: float(leg_weight) for t in ranked.index[:leg_size]}
        target.update({t: float(-leg_weight) for t in ranked.index[-leg_size:]})
        return target
