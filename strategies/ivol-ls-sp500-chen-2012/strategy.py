"""Idiosyncratic volatility long-short on S&P 500 stocks.

Paper: Chen, Z. and Petkova, R. (2012), "Does Idiosyncratic Volatility Proxy
for Risk Exposure?", Review of Financial Studies 25(9), 2745-2787.
doi:10.1093/rfs/hhs084

Rules (meta.json "rules"):
1. Decision date: the last session of each month. Universe: the S&P 500 members
   on that date that have a full 21-session window of daily closes. SPY is the
   market proxy and is never traded.
2. For each stock, compute simple daily returns over the last 21 sessions up to
   and including the decision date. Regress the stock's daily returns on SPY's
   daily returns (OLS with intercept) over the same window.
3. Idiosyncratic volatility = the standard deviation of the regression
   residuals over the 21 days (ddof=1).
4. Rank all eligible stocks by idiosyncratic volatility. The bottom 20%
   (lowest) form the long leg and the top 20% (highest) form the short leg.
5. Weights: each long stock gets +0.5/N_long and each short stock gets
   -0.5/N_short, so the long leg is 50% of NAV and the short leg is -50%.
   Gross exposure is 1 and net exposure is 0. SPY gets weight 0.
6. Hold until the next month-end, then recompute. Stocks outside both quintiles
   get weight 0. Idle capital earns nothing.

Implementation notes
* 21 daily returns need 22 closes: a stock is eligible only if all 22 closes in
  the window (the decision date and the 21 sessions before it) are present and
  positive. Stock and SPY returns share the same dates (same rows of ``prices``).
* OLS with intercept is computed in closed form on demeaned returns:
  beta = cov(r, m) / var(m), residual = (r - mean r) - beta * (m - mean m).
  The residual standard deviation uses ddof=1, as the rules state.
* Leg size = floor(0.2 * N), at least 1. Ties in IVOL are broken by ticker, so
  the sort is deterministic. With fewer than 2 eligible stocks, or a flat SPY
  window, the portfolio is flat.
* The engine's forced first decision (not a month-end) uses the same rule on the
  latest 21 returns.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 21          # daily returns in the regression
QUANTILE = 0.20      # bottom / top 20%
LEG_GROSS = 0.5      # each leg is 50% of NAV
MARKET = "SPY"


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(WINDOW + 1):]
        if len(window) < WINDOW + 1 or MARKET not in window.columns:
            return {}

        market = window[MARKET]
        if market.isna().any() or (market <= 0).any():
            return {}
        m = market.pct_change().iloc[1:]
        mc = m - m.mean()
        var_m = float((mc ** 2).sum())
        if not math.isfinite(var_m) or var_m <= 0.0:
            return {}

        stocks = [c for c in window.columns if c != MARKET]
        closes = window[stocks]
        eligible = closes.notna().all() & (closes > 0).all()
        closes = closes.loc[:, eligible]
        if closes.shape[1] < 2:
            return {}

        rets = closes.pct_change().iloc[1:]
        rc = rets - rets.mean()
        beta = rc.mul(mc, axis=0).sum() / var_m
        fitted = pd.DataFrame(
            np.outer(mc.to_numpy(), beta.to_numpy()), index=rc.index, columns=rc.columns
        )
        ivol = (rc - fitted).std(ddof=1)
        ivol = ivol[np.isfinite(ivol.to_numpy())]

        n = len(ivol)
        if n < 2:
            return {}
        k = max(1, int(math.floor(QUANTILE * n)))

        ranked = pd.DataFrame({"ivol": ivol.to_numpy(), "ticker": [str(t) for t in ivol.index]})
        ranked = ranked.sort_values(["ivol", "ticker"], kind="mergesort")
        longs = list(ranked["ticker"].iloc[:k])
        shorts = list(ranked["ticker"].iloc[-k:])

        out: dict[str, float] = {}
        for t in longs:
            out[t] = LEG_GROSS / k
        for t in shorts:
            out[t] = -LEG_GROSS / k
        return out
