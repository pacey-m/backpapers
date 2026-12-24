"""Low-minus-high climate policy uncertainty beta stocks (price proxy).

Paper: Treepongkaruna, S., Chan, K. F. and Malik, I. (2023), "Climate policy
uncertainty and the cross-section of stock returns", Finance Research Letters.
doi:10.1016/j.frl.2023.103837

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using the adjusted closes
   provided. SPY, ICLN and XLE are signal-only and always get weight 0.
2. Rebalance on the last session of each month.
3. Build the proxy factor F as the daily simple return of ICLN minus the daily
   simple return of XLE.
4. For each stock with a full 252-session window of daily returns up to and
   including the decision date, run an OLS regression of the stock's daily
   return on a constant, SPY's daily return and F. The stock's CPU beta is its
   coefficient on F.
5. Rank stocks by CPU beta. Go long the lowest 20% (equal weight, total long
   weight +0.5). Go short the highest 20% (equal weight, total short weight
   -0.5). All other stocks get weight 0.
6. Gross exposure is 1.0, with no leverage. Hold until the next month-end
   rebalance. Trades execute at the next session's close.

Implementation notes
* The window is the last 253 closes (252 simple returns ending at the decision
  date). A stock is used only if all 253 closes are present and positive, so
  every return in the window is finite; other stocks are skipped (weight 0).
* The OLS is solved for all stocks at once with numpy lstsq on the common
  252x3 design matrix [1, r_SPY, F].
* "20%" is read as floor(0.2 * N) stocks per leg (at least 1), where N is the
  number of stocks with a valid beta. Ties in beta are broken by ticker.
* Following the extraction notes, if fewer than 50 stocks have valid betas (or
  the ETF signal series are incomplete) the strategy returns None and does not
  trade. With the S&P 500 this should not happen in practice.
* The engine's forced first decision is not a month-end; the same rule is
  applied on it with the latest 252 sessions.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
QUANTILE = 0.20
LEG_WEIGHT = 0.5
MIN_STOCKS = 50
ETFS = ["SPY", "ICLN", "XLE"]


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "ICLN", "XLE"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW + 1 or any(e not in prices.columns for e in ETFS):
            return None
        window = prices.iloc[-(WINDOW + 1):]
        valid_px = window.notna().all() & (window > 0).all()
        if not all(bool(valid_px[e]) for e in ETFS):
            return None

        rets = (window / window.shift(1) - 1.0).iloc[1:]
        spy = rets["SPY"].to_numpy(dtype=float)
        factor = (rets["ICLN"] - rets["XLE"]).to_numpy(dtype=float)

        stocks = [c for c in prices.columns if c not in ETFS and bool(valid_px[c])]
        if len(stocks) < MIN_STOCKS:
            return None
        y = rets[stocks].to_numpy(dtype=float)
        finite = np.isfinite(y).all(axis=0)
        stocks = [s for s, ok in zip(stocks, finite) if ok]
        y = y[:, finite]
        if len(stocks) < MIN_STOCKS:
            return None

        x = np.column_stack([np.ones(WINDOW), spy, factor])
        coef, _, _, _ = np.linalg.lstsq(x, y, rcond=None)
        beta = pd.Series(coef[2], index=stocks).sort_index()
        beta = beta[np.isfinite(beta.to_numpy())].sort_values(kind="mergesort")
        n = len(beta)
        if n < MIN_STOCKS:
            return None

        k = max(1, int(math.floor(QUANTILE * n)))
        longs = list(beta.index[:k])
        shorts = list(beta.index[-k:])

        out: dict[str, float] = {e: 0.0 for e in ETFS}
        for t in longs:
            out[t] = LEG_WEIGHT / k
        for t in shorts:
            out[t] = -LEG_WEIGHT / k
        return out
