"""Low idiosyncratic volatility minus high, S&P 500 long-short.

Paper: Li, X., Sullivan, R. N. and Garcia-Feijoo, L. (2016), "The Low-Volatility
Anomaly: Market Evidence on Systematic Risk vs. Mispricing", Financial Analysts
Journal 72(1). doi:10.2469/faj.v72.n1.6

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time).
2. At each month-end, take the last 252 sessions of daily returns for each
   member with complete history. Use the equal-weighted average return of all
   members in the window as the market proxy.
3. For each stock, regress its daily returns on the market proxy returns (with
   an intercept). Idiosyncratic volatility is the standard deviation of the
   residuals.
4. Rank stocks by idiosyncratic volatility. Go long the lowest quintile at equal
   weights totalling +1.0 and short the highest quintile at equal weights
   totalling -1.0 (gross exposure 2.0).
5. Hold until the next month-end, then recompute the ranking and rebalance.
   All other stocks get weight 0.

Implementation notes
* Returns are simple daily returns. 252 returns need 253 closes, so
  lookback = 253. Stocks with any missing (or non-finite) return in the window
  are dropped; the market proxy is the equal-weighted mean return of the
  stocks that remain (the "members in the window" with complete history).
* OLS with intercept is computed in closed form for all stocks at once:
  beta = cov(r, m) / var(m), residual = (r - mean r) - beta * (m - mean m).
  The residual standard deviation uses ddof=1; since every stock has the same
  number of observations, the choice of ddof does not change the ranking.
* Quintile size is floor(n / 5) of the remaining stocks. Ties in idiosyncratic
  volatility are broken by ticker name, so the result is deterministic.
* If fewer than 50 stocks remain (or the window is shorter than 253 rows, or
  the market proxy has zero variance), no positions are held.
* The engine's forced first decision is not a month-end; the same rule is
  applied to the latest 253 rows there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252          # daily returns in the regression window
MIN_STOCKS = 50       # hold nothing if fewer stocks have complete history
QUINTILES = 5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW + 1:
            return {}
        window = prices.iloc[-(WINDOW + 1):]
        rets = window.pct_change().iloc[1:]
        rets = rets.replace([np.inf, -np.inf], np.nan).dropna(axis=1, how="any")
        if rets.shape[1] < MIN_STOCKS:
            return {}

        r = rets.to_numpy(dtype=float)
        m = r.mean(axis=1)
        m_dev = m - m.mean()
        var_m = float((m_dev ** 2).sum())
        if var_m <= 0.0:
            return {}
        r_dev = r - r.mean(axis=0)
        beta = (r_dev * m_dev[:, None]).sum(axis=0) / var_m
        resid = r_dev - np.outer(m_dev, beta)
        ivol = resid.std(axis=0, ddof=1)

        tickers = np.array([str(c) for c in rets.columns])
        order = np.lexsort((tickers, ivol))   # by ivol, then ticker
        k = len(order) // QUINTILES
        if k <= 0:
            return {}

        w = 1.0 / k
        out: dict[str, float] = {}
        for i in order[:k]:
            out[str(rets.columns[i])] = w
        for i in order[-k:]:
            out[str(rets.columns[i])] = -w
        return out
