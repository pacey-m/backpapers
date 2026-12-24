"""Attention-gated momentum long-short on S&P 500 stocks.

Paper: Jiang, L., Liu, J., Peng, L. and Wang, B. (2021), "Investor Attention
and Asset Pricing Anomalies", Review of Finance. doi:10.1093/rof/rfab032

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point-in-time). SPY is
   used only as a signal and always has weight 0.
2. Decision daily at the close of each session t.
3. Attention proxy: compute SPY's absolute daily close-to-close return for
   session t. Take the last 250 sessions of SPY absolute returns, including t.
   Day t is a high-attention day if its absolute return is at or above the
   70th percentile of that window.
4. Momentum signal for each stock: cumulative return from 252 sessions before t
   to 21 sessions before t (12-1 momentum). Exclude stocks with missing prices
   over that window.
5. If day t is a high-attention day: rank stocks by momentum. Go long the top
   decile with equal weights summing to +1.0 and short the bottom decile with
   equal weights summing to -1.0. Gross exposure is 2.0.
6. If day t is not a high-attention day: all weights are 0 (cash, earning
   nothing).
7. Trades execute at the next session's close under the engine's standard
   rule. Expect the strategy to be invested roughly 30% of sessions and in
   cash otherwise.

Implementation notes
* Percentile test (from the extraction notes): day t is high-attention when the
  fraction of the last 250 absolute SPY returns (t included) that are <= the
  return of t is at least 0.70.
* Momentum = P[t-21] / P[t-252] - 1, with t the last row of ``prices``. A stock
  qualifies only if it has a positive, non-missing price on every session from
  t-252 to t-21 inclusive.
* Decile size = max(1, floor(n / 10)) where n is the number of qualifying
  stocks. Ties in momentum are broken by ticker (stable sort on a
  ticker-sorted series).
* Safety guard from the extraction notes: if SPY's 250 returns are not all
  available, or fewer than 50 stocks qualify, all weights are 0.
* On every decision the full target is returned (rebalanced to equal weights
  on high-attention days, flat otherwise); SPY always gets 0.
* lookback = 260 sessions covers the 253 prices momentum needs and the 251
  prices the 250 SPY returns need.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
ATTN_WINDOW = 250
ATTN_PCTL = 0.70
MOM_START = 252   # sessions before t
MOM_END = 21      # sessions before t
MIN_STOCKS = 50
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat: dict[str, float] = {SIGNAL: 0.0}
        if SIGNAL not in prices.columns or len(prices) < MOM_START + 1:
            return flat

        # Attention proxy on SPY.
        abs_ret = prices[SIGNAL].pct_change().abs().iloc[-ATTN_WINDOW:]
        if len(abs_ret) < ATTN_WINDOW or bool(abs_ret.isna().any()):
            return flat
        today = float(abs_ret.iloc[-1])
        frac = float((abs_ret <= today).mean())
        if not frac >= ATTN_PCTL:
            return flat

        # 12-1 momentum on the stocks.
        stocks = [c for c in prices.columns if c != SIGNAL]
        window = prices[stocks].iloc[-(MOM_START + 1):-MOM_END]
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] < MIN_STOCKS:
            return flat
        mom = (window.iloc[-1] / window.iloc[0] - 1.0)
        mom = mom[mom.map(lambda v: math.isfinite(float(v)))]
        n = len(mom)
        if n < MIN_STOCKS:
            return flat

        ranked = mom.sort_index().sort_values(kind="mergesort")
        k = max(1, n // 10)
        shorts = list(ranked.index[:k])
        longs = list(ranked.index[-k:])

        out: dict[str, float] = dict(flat)
        for t in longs:
            out[str(t)] = LEG_GROSS / k
        for t in shorts:
            out[str(t)] = -LEG_GROSS / k
        return out
