"""Downside risk (coskewness) long-short in S&P 500 stocks.

Paper: Girardi, F. and Schneider, P. G. (2026), "Downside Risk Premia",
SSRN working paper. doi:10.2139/ssrn.7753958

Rules (meta.json "rules"):
1. Universe: on each month-end decision date, the stocks that are S&P 500
   members on that date and have a complete adjusted-close history over the
   last 253 sessions (252 daily returns). SPY's adjusted closes give the market
   return. SPY is a signal only and its weight is always 0.
2. For each stock, compute 252 daily simple returns r_i and the matching SPY
   returns r_m over the same sessions.
3. Regress r_i on a constant and r_m by OLS. Keep the residuals e_i. Compute
   the demeaned market return d_m = r_m - mean(r_m).
4. Standardized coskewness:
   coskew_i = mean(e_i * d_m^2) / ( sqrt(mean(e_i^2)) * mean(d_m^2) ).
5. Rank the eligible stocks by coskew_i. The long leg is the bottom quintile
   (most negative coskewness) and the short leg is the top quintile (most
   positive coskewness).
6. Weights: the long leg is equally weighted to a total of +100% of NAV and
   the short leg equally weighted to a total of -100% of NAV, for gross
   exposure of 2. All other stocks get weight 0.
7. Hold until the next month-end and recompute. Stocks that leave the index
   are dropped at the next rebalance.

Implementation notes
* The window is the last 253 closes up to and including the decision date.
  A stock is eligible only if all 253 closes are present and all 252 returns
  are finite. Stocks with zero residual variance are dropped.
* OLS with a constant: beta = mean(d_i * d_m) / mean(d_m^2) on demeaned
  returns, residual e_i = d_i - beta * d_m (identical to the OLS residuals).
* If SPY lacks a full window, the market variance is zero, or fewer than 25
  stocks are eligible, the strategy holds nothing (returns {}).
* Quintile size is floor(N/5), at least 1. Ties in coskewness are broken by
  ticker (stable sort of a ticker-sorted series), so results are deterministic.
* The engine's forced first decision is not a month-end; the latest close
  stands in for the month-end close there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW_CLOSES = 253          # 252 daily returns
MIN_STOCKS = 25
QUINTILES = 5
LEG_TOTAL = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW_CLOSES or MARKET not in prices.columns:
            return {}
        window = prices.iloc[-WINDOW_CLOSES:]
        market = window[MARKET]
        if market.isna().any():
            return {}

        stocks = window.drop(columns=[MARKET])
        stocks = stocks.loc[:, stocks.notna().all()]
        if stocks.shape[1] < MIN_STOCKS:
            return {}

        r_m = market.pct_change().iloc[1:].to_numpy(dtype=float)
        r_i = stocks.pct_change().iloc[1:]
        finite = np.isfinite(r_i.to_numpy(dtype=float)).all(axis=0)
        r_i = r_i.loc[:, finite]
        if not np.isfinite(r_m).all():
            return {}

        d_m = r_m - r_m.mean()
        var_m = float(np.mean(d_m ** 2))
        if not var_m > 0.0:
            return {}

        x = r_i.to_numpy(dtype=float)
        d_i = x - x.mean(axis=0)
        beta = (d_i * d_m[:, None]).mean(axis=0) / var_m
        resid = d_i - beta[None, :] * d_m[:, None]
        resid_var = np.mean(resid ** 2, axis=0)
        num = np.mean(resid * (d_m ** 2)[:, None], axis=0)

        ok = np.isfinite(resid_var) & (resid_var > 0.0)
        coskew = pd.Series(
            np.where(ok, num / (np.sqrt(np.where(ok, resid_var, 1.0)) * var_m), np.nan),
            index=r_i.columns,
        )
        coskew = coskew[np.isfinite(coskew.to_numpy())]
        n = len(coskew)
        if n < MIN_STOCKS:
            return {}

        ranked = coskew.sort_index().sort_values(kind="mergesort")
        k = max(n // QUINTILES, 1)
        longs = list(ranked.index[:k])
        shorts = list(ranked.index[-k:])

        out: dict[str, float] = {MARKET: 0.0}
        for t in longs:
            out[str(t)] = LEG_TOTAL / k
        for t in shorts:
            out[str(t)] = -LEG_TOTAL / k
        return out
