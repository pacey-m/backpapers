"""Aggregate volatility beta: long low, short high VIX sensitivity.

Paper: Ang, A., Hodrick, R. J., Xing, Y. and Zhang, X. (2006), "The
Cross-Section of Volatility and Expected Returns", Journal of Finance 61(1),
259-299. doi:10.3386/w10852

Rules (meta.json "rules"):
1. Rebalance on the last NYSE session of each month. The universe is the
   S&P 500 members on that date.
2. Take the estimation window as all sessions of the calendar month ending on
   the decision date (about 21 sessions).
3. For each session in the window, compute each stock's simple daily return and
   SPY's simple daily return from adjusted closes, and the change in VIX as the
   ^VIX close minus the previous session's ^VIX close (in index points). The
   first session of the month uses the last close of the previous month as its
   base.
4. Use only sessions where both the SPY return and the VIX change are available.
   A stock is eligible if it has at least 17 valid daily returns among those
   sessions.
5. For each eligible stock, run an ordinary least squares regression with an
   intercept on its own valid sessions:
   stock return = a + b_mkt * SPY return + b_vix * VIX change.
6. Rank eligible stocks by b_vix from lowest to highest. Let n be the number of
   eligible stocks divided by 5, rounded down.
7. Go long the n stocks with the lowest b_vix, each with weight +1.0/n (100% of
   NAV in total).
8. Short the n stocks with the highest b_vix, each with weight -1.0/n (100% of
   NAV in total).
9. All other stocks, SPY and ^VIX have zero weight. Positions are held until the
   next month-end rebalance.

Implementation notes
* The stock columns are every column of ``prices`` except SPY and ^VIX.
* Returns are never forward-filled: a missing price makes both that session's
  return and the next one invalid. The same applies to the VIX change.
* The engine's forced initial decision is not a month-end; there the window is
  the month to date.
* Ties in b_vix are broken by ticker name. Stocks whose regression design matrix
  is rank-deficient are not eligible.
* If n is 0, or fewer than 17 sessions have both an SPY return and a VIX change,
  all weights are zero.
* Weights are multiplied by (1 - 1e-9) so that floating-point rounding cannot
  push gross exposure above 2.
* lookback = 30 sessions covers the longest month plus the previous close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
VIX = "^VIX"
MIN_OBS = 17
QUANTILES = 5
LEG_GROSS = 1.0
ROUNDING_GUARD = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "^VIX"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns or VIX not in prices.columns:
            return {}

        months = prices.index.to_period("M")
        sessions_in_month = int((months == months[-1]).sum())
        if len(prices) <= sessions_in_month:
            return {}

        # The month's sessions plus the last session of the previous month.
        window = prices.iloc[-(sessions_in_month + 1):]
        returns = (window / window.shift(1) - 1.0).iloc[1:]
        market = returns[MARKET].to_numpy(dtype=float)
        vix_change = window[VIX].diff().iloc[1:].to_numpy(dtype=float)

        market_ok = np.isfinite(market) & np.isfinite(vix_change)
        if int(market_ok.sum()) < MIN_OBS:
            return {}

        stocks = [c for c in prices.columns if c not in (MARKET, VIX)]
        stock_returns = returns[stocks].to_numpy(dtype=float)
        design = np.column_stack([np.ones(len(market)), market, vix_change])

        betas: list[tuple[float, str]] = []
        for column, ticker in enumerate(stocks):
            y = stock_returns[:, column]
            valid = market_ok & np.isfinite(y)
            if int(valid.sum()) < MIN_OBS:
                continue
            coefficients, _, rank, _ = np.linalg.lstsq(design[valid], y[valid], rcond=None)
            if int(rank) < design.shape[1]:
                continue
            b_vix = float(coefficients[2])
            if np.isfinite(b_vix):
                betas.append((b_vix, ticker))

        n = len(betas) // QUANTILES
        if n == 0:
            return {}

        ranked = sorted(betas)
        size = LEG_GROSS / n * ROUNDING_GUARD
        target = {ticker: size for _, ticker in ranked[:n]}
        target.update({ticker: -size for _, ticker in ranked[-n:]})
        return target
