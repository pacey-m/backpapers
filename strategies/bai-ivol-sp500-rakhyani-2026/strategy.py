"""Betting Against Idiosyncratic Volatility (S&P 500, monthly quintiles).

Paper: Rakhyani, S. and Sehgal, S. (2026), "How Do Beta and Other Risk-Based
Portfolio Strategies Perform in Major Asian Markets?", International Journal
of Finance & Economics. doi:10.1002/ijfe.70329

Rules (meta.json "rules"):
1. On the last session of each month, take that day's S&P 500 members.
2. Compute simple daily returns over the most recent 21 sessions (22 closes up
   to and including the decision date) for every member and for SPY. Drop any
   member without all 22 closes.
3. For each remaining stock, run an OLS regression of its 21 daily returns on
   SPY's daily returns with an intercept. Idiosyncratic volatility (IVOL) is
   the standard deviation of the 21 residuals, with n-2 degrees of freedom.
4. Rank the stocks by IVOL. The lowest 20% (rounded down, at least 1 stock)
   form the long leg and the highest 20% form the short leg.
5. Weights: each long stock gets +1/N_long and each short stock gets
   -1/N_short, so the portfolio is +100% long and -100% short (gross 2).
   Every other stock and SPY get weight 0.
6. Hold the positions until the next month-end rebalance. Stocks that leave
   the index between rebalances are handled by the engine; nothing is
   re-sorted intra-month.

Implementation notes
* The last 22 rows of the window (decision date included) give 21 returns.
  A member with any missing or non-positive close in those rows is dropped.
* The OLS fit is vectorised: beta = cov(r_i, r_m) / var(r_m),
  alpha = mean(r_i) - beta * mean(r_m), and IVOL = sqrt(sum(resid^2) / (n - 2)).
* IVOL ties are broken by ticker: stocks are sorted on (IVOL, ticker). The long
  leg is the first n_q of that order and the short leg the last n_q, with
  n_q = max(1, floor(N / 5)).
* If SPY lacks the 22 closes, SPY's returns have zero variance, or fewer than
  10 stocks are valid, the strategy holds nothing (all weights 0).
* The engine's forced first decision is not a month-end. It is treated like
  any other decision.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
N_CLOSES = 22          # 21 daily returns
QUANTILE = 0.20
MIN_STOCKS = 10


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {MARKET: 0.0}
        if MARKET not in prices.columns or len(prices) < N_CLOSES:
            return flat
        window = prices.iloc[-N_CLOSES:]

        mkt = window[MARKET].to_numpy(dtype=float)
        if not np.all(np.isfinite(mkt)) or np.any(mkt <= 0.0):
            return flat
        rm = mkt[1:] / mkt[:-1] - 1.0
        n = rm.shape[0]
        dm = rm - rm.mean()
        var_m = float((dm ** 2).sum())
        if var_m <= 0.0:
            return flat

        stocks = window.drop(columns=[MARKET])
        valid = stocks.notna().all() & (stocks > 0.0).all()
        stocks = stocks.loc[:, valid]
        if stocks.shape[1] < MIN_STOCKS:
            return flat

        p = stocks.to_numpy(dtype=float)
        ri = p[1:] / p[:-1] - 1.0
        di = ri - ri.mean(axis=0)
        beta = (di * dm[:, None]).sum(axis=0) / var_m
        resid = di - beta[None, :] * dm[:, None]
        ivol = np.sqrt((resid ** 2).sum(axis=0) / (n - 2))

        table = pd.DataFrame({"ivol": ivol, "ticker": list(stocks.columns)})
        table = table[np.isfinite(table["ivol"])]
        if len(table) < MIN_STOCKS:
            return flat
        ordered = table.sort_values(["ivol", "ticker"])["ticker"].tolist()

        n_q = max(1, int(math.floor(len(ordered) * QUANTILE)))
        longs = ordered[:n_q]
        shorts = ordered[-n_q:]

        out: dict[str, float] = {MARKET: 0.0}
        for t in longs:
            out[t] = 1.0 / n_q
        for t in shorts:
            out[t] = -1.0 / n_q
        return out
