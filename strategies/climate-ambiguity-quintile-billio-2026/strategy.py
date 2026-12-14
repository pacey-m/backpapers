"""Climate-related return ambiguity quintile spread.

Paper: Billio, M., Guidolin, M., Izhakian, Y. and Rocciolo, F. (2026),
"Pricing Climate-Related Return Ambiguity", SSRN working paper.
doi:10.2139/ssrn.7803798

Rules (meta.json "rules"):
1. Decision date: last session of each month. Universe: S&P 500 members on
   that date that have at least 252 sessions of closes.
2. Climate proxy series c_t = daily return of ICLN minus daily return of SPY.
3. For each stock, over the last 252 sessions, regress the stock's daily return
   on a constant, the SPY daily return and c_t (multiple OLS).
4. The climate-related ambiguity score is the absolute value of the coefficient
   on c_t, multiplied by the standard deviation of c_t over the same window.
5. Rank stocks by score. Quintile 5 (highest) is the long leg and quintile 1
   (lowest) is the short leg.
6. Weights: equal weight within each leg, +0.5 total on the long leg and -0.5
   total on the short leg (gross exposure 1, dollar-neutral).
7. Hold until the next month-end rebalance. SPY and ICLN always have weight 0.

Implementation notes
* "The last 252 sessions" is read as 252 daily simple returns, which need the
  last 253 adjusted closes. A stock is eligible only if all 253 closes in that
  window are present and positive (stocks with any missing data are dropped).
  This is slightly stricter than "at least 252 closes" in rule 1 (one more
  close), the simplest reading that gives every stock a full 252-return window.
* The OLS is solved for all stocks at once: B = (X'X)^-1 X'Y with
  X = [1, r_SPY, c].
* std(c) uses the sample standard deviation (ddof=1); it is the same for every
  stock, so it does not change the ranking.
* Quintiles: stocks are sorted by score (ties broken by ticker); the stock at
  position i of n (0-based) is in quintile floor(5 i / n) + 1.
* SPY and ICLN are signal inputs only and are never traded.
* The engine's forced first decision is not a month-end; the same rule is
  applied on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252          # daily returns in the regression window
N_QUANTILES = 5
LEG_WEIGHT = 0.5
MARKET = "SPY"
CLIMATE = "ICLN"


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "ICLN"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW + 1 or MARKET not in prices.columns or CLIMATE not in prices.columns:
            return {}
        window = prices.iloc[-(WINDOW + 1):]
        rets = (window / window.shift(1) - 1.0).iloc[1:]

        mkt = rets[MARKET].to_numpy(dtype=float)
        clim = rets[CLIMATE].to_numpy(dtype=float) - mkt
        if not (np.isfinite(mkt).all() and np.isfinite(clim).all()):
            return {}

        stocks = [c for c in prices.columns if c not in (MARKET, CLIMATE)]
        closes = window[stocks]
        ok = closes.notna().all() & (closes > 0).all()
        eligible = [t for t in stocks if bool(ok[t])]
        if len(eligible) < N_QUANTILES:
            return {}

        y = rets[eligible].to_numpy(dtype=float)
        x = np.column_stack([np.ones(WINDOW), mkt, clim])
        coef = np.linalg.solve(x.T @ x, x.T @ y)
        score = np.abs(coef[2]) * float(np.std(clim, ddof=1))

        tickers = np.array(eligible)
        finite = np.isfinite(score)
        tickers, score = tickers[finite], score[finite]
        n = len(tickers)
        if n < N_QUANTILES:
            return {}

        order = np.lexsort((tickers, score))  # by score, ties by ticker
        quintile = (np.arange(n) * N_QUANTILES) // n
        short = [str(t) for t in tickers[order][quintile == 0]]
        long = [str(t) for t in tickers[order][quintile == N_QUANTILES - 1]]
        if not long or not short:
            return {}

        out: dict[str, float] = {}
        for t in long:
            out[t] = LEG_WEIGHT / len(long)
        for t in short:
            out[t] = -LEG_WEIGHT / len(short)
        return out
