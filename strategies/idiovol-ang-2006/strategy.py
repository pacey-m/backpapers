"""Idiosyncratic volatility: long calm stocks, short erratic stocks.

Paper: Ang, A., Hodrick, R. J., Xing, Y. and Zhang, X. (2006), "The
Cross-Section of Volatility and Expected Returns", Journal of Finance 61(1),
259-299. doi:10.3386/w10852

Rules (meta.json "rules"):
1. Decide at the last session of each month. The universe is the S&P 500
   members on that date.
2. The formation window is the daily simple returns of all sessions in the
   calendar month that ends on the decision date. The first return of the month
   is measured from the previous month's last close.
3. Build three daily factor proxies over the same sessions: market = return of
   SPY; size = return of IWM minus return of SPY; value = return of IWD minus
   return of IWF. No risk-free rate is subtracted.
4. A stock is eligible only if it has a close on every session of the window,
   including the previous month-end close, the window has at least 15 returns,
   and its returns are not all zero.
5. For each eligible stock, run an ordinary least squares regression of its
   daily returns on a constant and the three factor proxies. Its idiosyncratic
   volatility is the standard deviation of the residuals (sum of squared
   residuals divided by the number of returns minus 4, then square root).
6. Rank eligible stocks by idiosyncratic volatility. With N eligible stocks,
   take k = floor(N / 5).
7. Go long the k stocks with the lowest idiosyncratic volatility, each with
   weight +1.0 / k (100% of NAV in total).
8. Go short the k stocks with the highest idiosyncratic volatility, each with
   weight -1.0 / k (-100% of NAV in total).
9. All other stocks, and SPY, IWM, IWD and IWF, have weight zero. Positions are
   held until the next month-end, when the ranking is redone.

Implementation notes
* SPY, IWM, IWD and IWF are only regressors and are never ranked.
* Missing prices are not forward-filled.
* Weights are multiplied by 0.9999 so that floating-point sums cannot push
  gross exposure above 2.0.
* From the extraction notes: no positions are held if fewer than 50 stocks are
  eligible or any factor ETF return in the window is missing.
* The engine's one forced initial decision is not a month-end. There the window
  is the month to date, subject to the same 15-return minimum.
* Ties in idiosyncratic volatility are ordered by ticker name.
* lookback = 30 sessions covers the longest month plus the preceding close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FACTOR_ETFS = ["SPY", "IWM", "IWD", "IWF"]
MIN_RETURNS = 15
MIN_STOCKS = 50
N_PARAMS = 4          # constant plus three factors
N_GROUPS = 5          # quintiles
SIDE_GROSS = 1.0      # 100% of NAV on each side
SAFETY_SCALE = 0.9999


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "IWM", "IWD", "IWF"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if any(t not in prices.columns for t in FACTOR_ETFS):
            return {}

        # The decision month's sessions plus the one close before them.
        in_month = prices.index.to_period("M") == ctx.date.to_period("M")
        rows = np.flatnonzero(in_month)
        if len(rows) < MIN_RETURNS or rows[0] == 0:
            return {}
        window = prices.iloc[rows[0] - 1:]
        returns = (window / window.shift(1) - 1.0).iloc[1:]
        n_returns = len(returns)

        etf = returns[FACTOR_ETFS]
        if not np.isfinite(etf.to_numpy(dtype=float)).all():
            return {}

        stocks = sorted(t for t in prices.columns if t not in FACTOR_ETFS)
        complete = window[stocks].notna().all()
        moved = (returns[stocks] != 0.0).any()
        eligible = [t for t in stocks if complete[t] and moved[t]]
        if len(eligible) < MIN_STOCKS:
            return {}

        factors = np.column_stack([
            np.ones(n_returns),
            etf["SPY"].to_numpy(dtype=float),
            (etf["IWM"] - etf["SPY"]).to_numpy(dtype=float),
            (etf["IWD"] - etf["IWF"]).to_numpy(dtype=float),
        ])
        y = returns[eligible].to_numpy(dtype=float)
        coef = np.linalg.lstsq(factors, y, rcond=None)[0]
        residuals = y - factors @ coef
        ivol = np.sqrt((residuals ** 2).sum(axis=0) / (n_returns - N_PARAMS))

        # ``eligible`` is in ticker order, so a stable sort breaks ties by name.
        ranked = pd.Series(ivol, index=eligible).sort_values(kind="stable")
        k = len(ranked) // N_GROUPS
        weight = SIDE_GROSS / k * SAFETY_SCALE

        target = {t: float(weight) for t in ranked.index[:k]}
        target.update({t: float(-weight) for t in ranked.index[-k:]})
        return target
