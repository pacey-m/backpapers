"""Transitory idiosyncratic volatility long-short on point-in-time S&P 500 members.

Paper: Detzel, A. L. (2026), "Two Idiosyncratic Volatility Puzzles", SSRN
Working Paper. doi:10.2139/ssrn.7731819

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each month-end decision date with at least
   294 sessions of non-missing adjusted closes in the window. SPY is used as the
   market return and is never traded (weight 0).
2. Daily simple returns are computed from adjusted closes for each stock and
   for SPY.
3. Monthly blocks: split the most recent 294 sessions into 14 consecutive blocks
   of 21 sessions. The last block ends on the decision date. Number the blocks
   m = 1 (oldest) to 14 (most recent).
4. IVOL of a stock in block m: run an OLS regression of the stock's 21 daily
   returns on a constant and SPY's daily returns in that block. IVOL is the
   standard deviation of the 21 residuals, using ddof = 2. Compute it for each
   block 1 to 14.
5. Long-run IVOL: define L_m as the mean of the stock's IVOL over the 12 blocks
   m-11 to m.
6. Forecast model, estimated on past data only: across all eligible stocks, run
   a cross-sectional OLS of IVOL in block 14 on a constant, IVOL in block 13 and
   L_13 (the mean of blocks 2 to 13). Call the coefficients a, b and c.
7. Expected IVOL (the forecast of next month's IVOL):
   E = a + b * IVOL_14 + c * L_14, where L_14 is the mean of blocks 3 to 14.
8. Transitory IVOL: T = IVOL_14 - E.
9. Rank the eligible stocks on T. Go long the bottom quintile (lowest T) with
   equal weights summing to +0.5 of NAV. Go short the top quintile (highest T)
   with equal weights summing to -0.5 of NAV. All other stocks get weight 0.
   Gross exposure is 1 and there is no cash investment beyond this.
10. Rebalance on the last session of each month and hold the weights until the
    next month-end.

Implementation notes
* 294 daily returns (14 blocks x 21) need 295 closes, so a stock is eligible
  only if its last 295 closes are all present (the rule's "294 sessions" read
  as 294 sessions of returns, which is the simplest reading that makes every
  block full). Stocks with any missing or non-finite return are dropped; no
  partial blocks are used.
* SPY is identified by name, is never ranked and never gets a weight. If SPY's
  returns are missing or have zero variance in a block, the strategy holds
  nothing that month.
* If fewer than 50 eligible stocks remain, or the cross-sectional regression is
  rank-deficient or non-finite, all weights are zero ({}).
* Stocks with non-finite T are dropped. Quintile size is floor(N / 5) names at
  each end; ties in T are broken by ticker so the result is deterministic.
* If the window has fewer than 295 rows, nothing is held.
* The engine's forced first decision is not a month-end; the same rules apply
  there with the window ending on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
N_BLOCKS = 14
BLOCK_LEN = 21
LONG_RUN_BLOCKS = 12
N_RETURNS = N_BLOCKS * BLOCK_LEN  # 294
MIN_STOCKS = 50
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns or len(prices) < N_RETURNS + 1:
            return {}
        window = prices.iloc[-(N_RETURNS + 1):]

        mkt_px = window[MARKET].to_numpy(dtype=float)
        mkt = mkt_px[1:] / mkt_px[:-1] - 1.0
        if not np.all(np.isfinite(mkt)):
            return {}

        stocks = window.drop(columns=[MARKET])
        stocks = stocks.loc[:, stocks.notna().all()]
        px = stocks.to_numpy(dtype=float)
        with np.errstate(divide="ignore", invalid="ignore"):
            rets = px[1:] / px[:-1] - 1.0
        ok = np.all(np.isfinite(rets), axis=0)
        tickers = stocks.columns[ok]
        rets = rets[:, ok]
        if len(tickers) < MIN_STOCKS:
            return {}

        # Per-block market-model residual volatility, vectorised over stocks.
        y = rets.reshape(N_BLOCKS, BLOCK_LEN, -1)
        x = mkt.reshape(N_BLOCKS, BLOCK_LEN)
        xd = x - x.mean(axis=1, keepdims=True)
        yd = y - y.mean(axis=1, keepdims=True)
        sxx = (xd ** 2).sum(axis=1)
        if np.any(sxx <= 0.0):
            return {}
        beta = (xd[:, :, None] * yd).sum(axis=1) / sxx[:, None]
        resid = yd - beta[:, None, :] * xd[:, :, None]
        ivol = np.sqrt((resid ** 2).sum(axis=1) / (BLOCK_LEN - 2))  # (14, N)

        ivol13 = ivol[N_BLOCKS - 2]
        ivol14 = ivol[N_BLOCKS - 1]
        l13 = ivol[N_BLOCKS - 1 - LONG_RUN_BLOCKS:N_BLOCKS - 1].mean(axis=0)
        l14 = ivol[N_BLOCKS - LONG_RUN_BLOCKS:N_BLOCKS].mean(axis=0)

        design = np.column_stack([np.ones(len(tickers)), ivol13, l13])
        if not np.all(np.isfinite(design)) or not np.all(np.isfinite(ivol14)):
            return {}
        coef, _, rank, _ = np.linalg.lstsq(design, ivol14, rcond=None)
        if rank < 3 or not np.all(np.isfinite(coef)):
            return {}
        a, b, c = coef
        expected = a + b * ivol14 + c * l14
        transitory = ivol14 - expected

        ranked = pd.DataFrame({"ticker": list(tickers), "t": transitory})
        ranked = ranked[np.isfinite(ranked["t"].to_numpy())]
        n = len(ranked)
        if n < MIN_STOCKS:
            return {}
        k = n // 5
        if k == 0:
            return {}
        ranked = ranked.sort_values(["t", "ticker"], kind="mergesort")
        longs = ranked["ticker"].iloc[:k].tolist()
        shorts = ranked["ticker"].iloc[-k:].tolist()

        w_long = SIDE_WEIGHT / k
        out: dict[str, float] = {str(t): float(w_long) for t in longs}
        for t in shorts:
            out[str(t)] = float(-w_long)
        return out
