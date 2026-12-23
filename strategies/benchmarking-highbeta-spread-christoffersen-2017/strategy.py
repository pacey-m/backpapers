"""Benchmarking demand for high beta: beta-neutral low-minus-high beta spread.

Paper: Christoffersen, S. E. K. and Simutin, M. (2017), "On the Demand for
High-Beta Stocks: Evidence from Mutual Funds", Review of Financial Studies.
doi:10.1093/rfs/hhx022 (implemented from the abstract only; see meta.json).

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time), plus SPY
   used only for its returns; SPY's weight is always 0.
2. Decision on the last session of each month. For each member with at least
   252 sessions of valid prices, compute daily simple returns over the last 252
   sessions and the OLS beta of the stock's returns on SPY's returns (cov/var).
3. Shrink each beta toward 1: beta_adj = 0.6*beta + 0.4.
4. Rank stocks by beta_adj. The long leg is the lowest quintile; the short leg
   is the highest quintile. Weight equally within each leg.
5. Beta-neutral sizing: let bL and bH be the mean beta_adj of the long and short
   legs. Set raw leg weights wL = 1/bL and wS = 1/bH, then scale both by
   1.6/(wL+wS). The long leg holds total weight +scaled wL, spread equally over
   its stocks, and the short leg holds total weight -scaled wS, spread equally
   over its stocks. Gross exposure is therefore 1.6, below the cap of 2.
6. Hold until the next month-end rebalance, when all weights are recomputed.
   Any residual capital stays in cash and earns nothing. The strategy is always
   invested in both legs.

Implementation notes
* 252 daily returns need 253 prices: a stock qualifies only if its last 253
  closes are all present and positive (missing prices in the window drop it).
  SPY must satisfy the same condition, otherwise the strategy holds cash.
* Quintile size k = floor(N / 5) stocks per leg, where N is the number of
  qualifying stocks. Ranking ties are broken by ticker so the result is
  deterministic.
* Safety guards (from the extraction notes): if a leg would have fewer than 5
  stocks, or bL / bH is not positive, or SPY's return variance is zero, the
  strategy holds cash ({}).
* The engine's forced first decision is not a month-end; the same computation
  is applied there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW = 252            # daily returns in the beta window
SHRINK = 0.6            # beta_adj = SHRINK * beta + (1 - SHRINK)
QUANTILES = 5
GROSS = 1.6
MIN_LEG = 5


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
        if len(stocks) < QUANTILES * MIN_LEG:
            return {}

        px = window[stocks].to_numpy(dtype=float)
        mk = window[MARKET].to_numpy(dtype=float)
        rets = px[1:] / px[:-1] - 1.0
        mret = mk[1:] / mk[:-1] - 1.0

        m_dev = mret - mret.mean()
        var_m = float((m_dev ** 2).sum())
        if var_m <= 0.0:
            return {}
        r_dev = rets - rets.mean(axis=0)
        beta = (r_dev * m_dev[:, None]).sum(axis=0) / var_m
        beta_adj = SHRINK * beta + (1.0 - SHRINK)

        table = pd.DataFrame({"b": beta_adj, "t": stocks})
        table = table[np.isfinite(table["b"].to_numpy())]
        table = table.sort_values(["b", "t"], kind="mergesort")
        k = len(table) // QUANTILES
        if k < MIN_LEG:
            return {}
        low = table.iloc[:k]
        high = table.iloc[-k:]

        b_low = float(low["b"].mean())
        b_high = float(high["b"].mean())
        if b_low <= 0.0 or b_high <= 0.0:
            return {}
        w_long = 1.0 / b_low
        w_short = 1.0 / b_high
        scale = GROSS / (w_long + w_short)
        long_each = scale * w_long / k
        short_each = scale * w_short / k

        out: dict[str, float] = {MARKET: 0.0}
        for t in low["t"]:
            out[str(t)] = float(long_each)
        for t in high["t"]:
            out[str(t)] = float(-short_each)
        return out
