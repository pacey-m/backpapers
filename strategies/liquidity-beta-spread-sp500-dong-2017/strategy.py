"""Liquidity beta long-short spread in S&P 500 stocks.

Paper: Dong, X., Feng, S. H. and Sadka, R. (2017), "Liquidity Risk and Mutual
Fund Performance", Management Science. doi:10.1287/mnsc.2017.2851
(The paper sorts mutual funds. This strategy carries the sort over to
individual S&P 500 stocks as a loose proxy; see meta.replication.)

Rules (meta.json "rules"):
1. Liquidity proxy: the daily return of HYG minus the daily return of IEF. It
   falls when credit liquidity and risk appetite deteriorate, so a high loading
   means the stock is hurt by illiquidity.
2. At each month-end, take the current S&P 500 members that have at least 252
   sessions of valid daily closes.
3. For each stock, regress its daily returns over the last 252 sessions on the
   market return (the equal-weight mean return of the current members) and the
   liquidity proxy return. The coefficient on the proxy is the stock's
   liquidity beta.
4. Rank stocks by liquidity beta. Go long the top quintile and short the bottom
   quintile, with equal weights inside each leg: +1.0 total long and -1.0 total
   short (gross exposure 2.0).
5. Hold until the next month-end, then recompute the ranking and reset the
   weights. HYG and IEF always have weight 0.
6. The strategy is dollar-neutral, so it is expected to be in the market in
   both directions at all times.

Implementation notes
* 252 daily returns need 253 closes, so lookback = 253. A stock is eligible
  only if all 253 closes in the window are valid (positive and finite). This
  reads rule 2's "252 sessions" as 252 returns, which is what rule 3 needs.
  Stocks with any NaN in the window are dropped.
* Returns are simple close-to-close returns, computed as p_t / p_{t-1} - 1.
* The market return on each day is the equal-weight mean of the daily returns
  of all current members that have a return that day (the extra tickers HYG
  and IEF are excluded). Only that day's members enter the mean.
* The regression is ordinary least squares with an intercept, solved for all
  eligible stocks at once with numpy.linalg.lstsq.
* Quintile size is k = max(1, floor(n / 5)), where n is the number of eligible
  stocks. Ties in liquidity beta are broken by ticker. Each long gets +1/k and
  each short gets -1/k.
* If HYG or IEF lack data in the window, or fewer than two stocks are
  eligible, the strategy holds nothing.
* The engine's forced first decision is not a month-end. The same ranking is
  computed there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252          # daily returns in the regression
QUINTILES = 5
LEG_GROSS = 1.0
CREDIT = "HYG"
TREASURY = "IEF"
EXTRA = (CREDIT, TREASURY)


class Strategy(BaseStrategy):
    universe = ["SP500", "HYG", "IEF"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {CREDIT: 0.0, TREASURY: 0.0}
        if len(prices) < WINDOW + 1 or CREDIT not in prices or TREASURY not in prices:
            return flat

        px = prices.iloc[-(WINDOW + 1):]
        px = px.where(px > 0.0)  # non-positive closes are treated as invalid
        rets = (px / px.shift(1) - 1.0).iloc[1:]
        rets = rets.replace([np.inf, -np.inf], np.nan)

        stocks = [c for c in prices.columns if c not in EXTRA]
        stock_rets = rets[stocks]

        # Liquidity proxy and equal-weight market return of current members.
        liq = rets[CREDIT] - rets[TREASURY]
        mkt = stock_rets.mean(axis=1, skipna=True)
        if not (np.isfinite(liq.to_numpy()).all() and np.isfinite(mkt.to_numpy()).all()):
            return flat

        # Eligible stocks: all closes and returns in the window are valid.
        valid = px[stocks].notna().all() & stock_rets.notna().all()
        eligible = sorted(valid[valid].index)
        n = len(eligible)
        if n < 2:
            return flat

        X = np.column_stack([np.ones(WINDOW), mkt.to_numpy(), liq.to_numpy()])
        Y = stock_rets[eligible].to_numpy(dtype=float)
        coef, _, _, _ = np.linalg.lstsq(X, Y, rcond=None)
        liq_beta = coef[2]
        if not np.isfinite(liq_beta).all():
            return flat

        # Sort by beta, breaking ties by ticker. eligible is already sorted by
        # ticker, so a stable sort keeps the ticker order within ties.
        order = np.argsort(liq_beta, kind="stable")
        k = max(1, n // QUINTILES)
        if 2 * k > n:
            return flat
        shorts = [eligible[i] for i in order[:k]]
        longs = [eligible[i] for i in order[-k:]]

        w = dict(flat)
        for t in longs:
            w[t] = LEG_GROSS / k
        for t in shorts:
            w[t] = -LEG_GROSS / k
        return {t: float(v) for t, v in w.items()}
