"""Coskewness long-short in individual stocks.

Paper: Oyedeko, Y. O., Kolawole, O. S., Samson, R. and Voloshyna, O. (2023),
"Moderating Effect of Tactical Asset Allocation on the Risk-Return Relationship
in the Nigerian Stock Market", Oblik i finansi 2(100), 83-91.
doi:10.33146/2307-9878-2023-2(100)-83-91

Rules (meta.json "rules"):
1. At the last session of each month, take the S&P 500 members on that date.
2. For each stock and for SPY, compute simple daily returns from adjusted closes
   over the last 252 sessions (253 closes ending on the decision date). Only
   stocks with all 252 returns available are eligible.
3. For each eligible stock, run an ordinary least squares regression with an
   intercept over those 252 days of the stock's return on two regressors: SPY's
   daily return r_m and r_m squared. No risk-free rate is subtracted. The
   coefficient on r_m squared is the stock's coskewness loading.
4. Rank the eligible stocks by the coskewness loading. The long leg is the top
   fifth (highest, most positive loadings) and the short leg is the bottom fifth
   (lowest, most negative loadings). Each leg has floor(N/5) stocks, where N is
   the number of eligible stocks.
5. Weight stocks equally within each leg: the long leg totals +50% of NAV and
   the short leg totals -50% of NAV.
6. SPY always has a weight of zero. The rest of the capital is uninvested.
   Positions are held until the next month-end rebalance.

Implementation notes
* SPY is only the market series; it is never ranked.
* Returns are not forward-filled: a missing close makes the stock ineligible.
* As a data guard (from the extraction notes), all weights are zero if SPY lacks
  any of its 253 closes or fewer than 50 stocks are eligible.
* All regressions share one design matrix, so they are solved in one lstsq call.
* Equal loadings are ordered by ticker name, so the result is deterministic.
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
RETURN_DAYS = 252
QUANTILES = 5
LEG_GROSS = 0.50
MIN_ELIGIBLE = 50


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = RETURN_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns or len(prices) < RETURN_DAYS + 1:
            return {}
        window = prices.iloc[-(RETURN_DAYS + 1):]

        market_close = window[MARKET].to_numpy(dtype=float)
        market = market_close[1:] / market_close[:-1] - 1.0
        if not np.isfinite(market).all():
            return {}

        stocks = sorted(t for t in window.columns if t != MARKET)
        closes = window[stocks].to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0
        complete = np.isfinite(returns).all(axis=0)
        eligible = [t for t, ok in zip(stocks, complete) if ok]
        if len(eligible) < MIN_ELIGIBLE:
            return {}

        design = np.column_stack([np.ones(RETURN_DAYS), market, market ** 2])
        coefficients = np.linalg.lstsq(design, returns[:, complete], rcond=None)[0]
        loadings = pd.Series(coefficients[2], index=eligible)

        ranked = loadings.sort_values(kind="stable").index
        leg_size = len(ranked) // QUANTILES
        stock_weight = LEG_GROSS / leg_size

        target = {MARKET: 0.0}
        for ticker in ranked[-leg_size:]:
            target[ticker] = float(stock_weight)
        for ticker in ranked[:leg_size]:
            target[ticker] = float(-stock_weight)
        return target
