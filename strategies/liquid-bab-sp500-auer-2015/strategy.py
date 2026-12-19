"""Liquid betting against beta in large-cap stocks.

Paper: Auer, B. R. and Schuhmacher, F. (2015), "Liquid Betting against Beta in
Dow Jones Industrial Average Stocks", Financial Analysts Journal 71(6).
doi:10.2469/faj.v71.n6.4

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (last session of each
   month). SPY is used only as the market proxy and always has weight 0.
2. For each stock with at least 252 sessions of valid history, compute daily
   simple returns over the last 252 sessions and estimate beta as
   cov(stock, SPY)/var(SPY). Shrink it: beta_s = 0.6*beta + 0.4.
3. Rank stocks by beta_s. Let z be the rank (1 = lowest beta) and
   k = z - mean(z). Long-leg raw weights are the positive k values divided by
   their sum; short-leg raw weights are the absolute negative k values divided
   by their sum (so each leg sums to 1).
4. Beta-neutral scaling: long leg weight = raw / beta_L, where beta_L is the
   raw-weighted average beta_s of the long leg. Short leg weight =
   -raw / beta_H, where beta_H is the same average for the short leg.
5. If gross exposure (sum of absolute weights) exceeds 2, scale all weights
   down proportionally so gross = 2. Do not use leverage beyond that. Any
   remainder stays in cash.
6. Hold until the next month-end rebalance, when all weights are recomputed.

Implementation notes
* Ambiguity in rule 3: with z = 1 for the lowest beta, the positive k values
  belong to the HIGH-beta stocks, yet the summary, the rationale, the strategy's
  name and rule 4 (long leg scaled by beta_L, short leg by beta_H) all say the
  portfolio is long low beta and short high beta. We follow that intent, as in
  Frazzini-Pedersen: the low-beta side (k < 0) is the long leg with raw weights
  |k| / sum|k|, and the high-beta side (k > 0) is the short leg with raw
  weights k / sum k. Each leg sums to 1 before scaling.
* "Valid history": the last 253 closes (giving 252 daily returns) must all be
  present and positive; stocks with any missing value in that window are
  dropped. SPY returns are aligned by date on the same rows.
* Ranks use method="average" (ties are practically impossible and the result
  is deterministic). Beta uses the sample covariance and variance (same ddof,
  so it cancels).
* If either leg is empty, or SPY's variance is zero, the portfolio holds cash.
* The engine's forced first decision is not a month-end; the same rules apply.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW = 252          # daily returns used for beta
SHRINK_WEIGHT = 0.6
SHRINK_TARGET = 1.0   # 0.6*beta + 0.4*1.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns or len(prices) < WINDOW + 1:
            return {}
        window = prices.iloc[-(WINDOW + 1):]
        valid = window.notna().all() & (window > 0).all()
        if not bool(valid.get(MARKET, False)):
            return {}
        stocks = [c for c in window.columns if c != MARKET and bool(valid[c])]
        if len(stocks) < 2:
            return {}

        data = window[stocks + [MARKET]].astype(float)
        rets = (data / data.shift(1) - 1.0).iloc[1:]
        mkt = rets[MARKET]
        stock_rets = rets[stocks]
        mkt_dm = mkt - mkt.mean()
        var_m = float((mkt_dm ** 2).sum())
        if not np.isfinite(var_m) or var_m <= 0.0:
            return {}
        cov = stock_rets.sub(stock_rets.mean()).mul(mkt_dm, axis=0).sum()
        beta = cov / var_m
        beta_s = SHRINK_WEIGHT * beta + (1.0 - SHRINK_WEIGHT) * SHRINK_TARGET
        beta_s = beta_s[np.isfinite(beta_s)]
        if len(beta_s) < 2:
            return {}

        z = beta_s.rank(method="average")
        k = z - z.mean()
        low = k[k < 0].abs()    # long leg: low beta
        high = k[k > 0]         # short leg: high beta
        if low.sum() <= 0.0 or high.sum() <= 0.0:
            return {}
        raw_long = low / low.sum()
        raw_short = high / high.sum()
        beta_l = float((raw_long * beta_s[raw_long.index]).sum())
        beta_h = float((raw_short * beta_s[raw_short.index]).sum())
        if beta_l <= 0.0 or beta_h <= 0.0:
            return {}

        w = pd.concat([raw_long / beta_l, -raw_short / beta_h])
        gross = float(w.abs().sum())
        if gross > MAX_GROSS:
            w = w * (MAX_GROSS / gross)

        out = {str(t): float(v) for t, v in w.items() if np.isfinite(v) and v != 0.0}
        out[MARKET] = 0.0
        return out
