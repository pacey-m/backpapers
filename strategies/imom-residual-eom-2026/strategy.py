"""Idiosyncratic (residual) momentum, 12-2 months, on S&P 500 members.

Paper: Eom, C. (2026), "Cross-Sectional Momentum and Idiosyncratic Momentum:
Different Portfolios, Same Phenomenon", SSRN. doi:10.2139/ssrn.7766358

Rules (meta.json "rules"):
1. Rebalance on the last session of each month (decision date t), using the
   S&P 500 members on that date.
2. Compute daily simple returns for every member stock and for SPY over the
   last 252 sessions ending at t.
3. For each stock with complete prices over those 252 sessions, run an OLS
   regression of its daily returns on SPY's daily returns, with an intercept,
   over all 252 sessions. Keep the daily residuals (actual return minus alpha
   minus beta times the SPY return). Skip stocks with missing prices in the
   window.
4. Formation window: the residuals from session t-251 through session t-21
   (months -12 to -2), which skips the most recent ~21 sessions.
5. Signal for each stock = sum of its residuals over the formation window
   divided by the standard deviation of those same residuals.
6. Rank the eligible stocks by the signal. Go long the top decile (10%) in
   equal weights summing to +1.0 and short the bottom decile in equal weights
   summing to -1.0 (gross exposure 2, dollar neutral).
7. Hold until the next month-end rebalance. SPY always has weight 0. Stocks
   not in either decile have weight 0.

Implementation notes
* 252 daily returns need 253 closes, so the last 253 rows of ``prices`` are
  used; a stock is eligible only if all 253 closes are present (and SPY too).
  With fewer than 253 rows, no positions are held.
* OLS is vectorised: beta = cov(r_i, r_m) / var(r_m), alpha = mean(r_i) -
  beta * mean(r_m), over all 252 returns.
* The formation residuals are positions 0..230 of the 252 (sessions t-251 to
  t-21); their standard deviation uses ddof=1. Stocks whose signal is not
  finite (e.g. zero residual volatility) are skipped.
* Fewer than 20 eligible stocks: all weights zero. Decile size is
  max(1, floor(N/10)). Ties are broken by ticker (alphabetical).
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close as t.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
N_RETURNS = 252
SKIP = 21
FORMATION = N_RETURNS - SKIP  # 231 residuals: t-251 .. t-21
MIN_STOCKS = 20
DECILE = 0.10


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < N_RETURNS + 1 or MARKET not in prices.columns:
            return {}
        window = prices.iloc[-(N_RETURNS + 1):]
        if window[MARKET].isna().any():
            return {}

        stocks = [c for c in window.columns if c != MARKET]
        stock_px = window[stocks]
        complete = stock_px.columns[stock_px.notna().all().to_numpy()]
        if len(complete) < MIN_STOCKS:
            return {}

        rets = stock_px[complete].pct_change().iloc[1:].to_numpy(dtype=float)
        mkt = window[MARKET].pct_change().iloc[1:].to_numpy(dtype=float)

        m_dev = mkt - mkt.mean()
        var_m = float((m_dev ** 2).sum())
        if var_m <= 0.0 or not math.isfinite(var_m):
            return {}
        r_mean = rets.mean(axis=0)
        beta = (m_dev[:, None] * (rets - r_mean)).sum(axis=0) / var_m
        alpha = r_mean - beta * mkt.mean()
        resid = rets - alpha[None, :] - mkt[:, None] * beta[None, :]

        form = resid[:FORMATION]
        sd = form.std(axis=0, ddof=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            signal = form.sum(axis=0) / sd

        sig = pd.DataFrame({"ticker": list(complete), "signal": signal})
        sig = sig[np.isfinite(sig["signal"].to_numpy())]
        n = len(sig)
        if n < MIN_STOCKS:
            return {}

        k = max(1, int(math.floor(n * DECILE)))
        longs = sig.sort_values(["signal", "ticker"], ascending=[False, True])["ticker"].iloc[:k]
        shorts = sig.sort_values(["signal", "ticker"], ascending=[True, True])["ticker"].iloc[:k]

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = 1.0 / k
        for t in shorts:
            out[str(t)] = -1.0 / k
        return out
