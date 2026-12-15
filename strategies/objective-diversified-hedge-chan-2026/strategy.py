"""SPY-hedged S&P 500 basket with objective-diversified hedge ratios.

Paper: Chan, B. S. F. and Chu, C. C. F. (2026), "Objective Diversification of
Dynamic Hedging", arXiv:2611.10333.

Rules (meta.json "rules"):
1. Instruments: the S&P 500 members on each decision date (point in time) and
   SPY. SPY is used only as the hedge instrument.
2. Rebalance on the last session of each week. Use the last 90 sessions of
   daily simple returns, for each stock and for SPY. Skip a stock if it lacks
   the full 90 paired returns.
3. For each eligible stock i, compute five hedge ratios beta_k by minimising
   the in-window objective of e = r_i - beta*r_SPY over beta. Use a grid search
   over beta from -1.0 to 3.0 in steps of 0.05 for the non-OLS ones.
4. (1) MV: OLS beta = cov(r_i, r_SPY)/var(r_SPY). (2) LAD: minimise the mean
   of |e|. (3) Semivariance: minimise the mean of max(-e,0)^2. (4) Quantile:
   minimise the mean pinball loss with tau=0.10, rho(u)=u*(tau - 1{u<0}).
   (5) ES: minimise the empirical CVaR at alpha=0.90 of the loss L=-e.
   Concretely, CVaR is the mean of the largest 10% of L values, with the 90%
   empirical quantile used as q.
5. The stock's hedge ratio is the simple average of the five betas, clipped
   to [-1, 3].
6. Target weights: each eligible stock gets +1/N, where N is the number of
   eligible stocks. SPY gets minus the sum over stocks of (1/N)*beta_i. If the
   sum of absolute weights exceeds 2, scale all weights down proportionally.
7. Hold until the next weekly rebalance. No cash interest is earned on unused
   capital.

Implementation notes
* The window is the last 91 closes (90 daily simple returns). A stock is
  eligible only if all 91 of its closes are present and its 90 returns are
  finite; SPY must have the same, otherwise the strategy holds nothing.
* SPY is excluded from the stock basket by name.
* The beta grid has 81 points (-1.00, -0.95, ..., 3.00). Losses are computed
  vectorised as a (stocks x grid x 90) array; ties in the grid search go to the
  lowest beta (first minimum), which is deterministic.
* ES/CVaR: with q the 90% empirical quantile (the 81st of 90 order
  statistics), q + sum(max(L-q,0))/(0.10*n) equals the mean of the largest
  ceil(0.10*n) = 9 losses, which is what is computed.
* OLS uses the sample covariance and variance with the same normalisation.
* The forced first decision is not a week-end; the same rule is applied there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
WINDOW = 90                      # daily returns
BETA_GRID = np.round(np.arange(-1.0, 3.0 + 1e-9, 0.05), 10)
TAU = 0.10                       # pinball quantile
ES_ALPHA = 0.90
BETA_MIN, BETA_MAX = -1.0, 3.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "W"
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if HEDGE not in prices.columns or len(prices) < WINDOW + 1:
            return {}
        window = prices.iloc[-(WINDOW + 1):]
        rets = window.pct_change().iloc[1:]

        r_m = rets[HEDGE].to_numpy(dtype=float)
        if not np.all(np.isfinite(r_m)):
            return {}

        stocks = window.drop(columns=[HEDGE])
        complete = stocks.notna().all(axis=0)
        stock_rets = rets.drop(columns=[HEDGE]).loc[:, complete]
        finite = np.isfinite(stock_rets.to_numpy(dtype=float)).all(axis=0)
        stock_rets = stock_rets.loc[:, finite]
        tickers = sorted(stock_rets.columns)
        if not tickers:
            return {}
        R = stock_rets[tickers].to_numpy(dtype=float).T          # (N, T)

        # (1) MV / OLS
        m_c = r_m - r_m.mean()
        var_m = float((m_c ** 2).sum())
        if var_m <= 0.0:
            return {}
        r_c = R - R.mean(axis=1, keepdims=True)
        beta_ols = (r_c @ m_c) / var_m

        # Residuals over the grid: (N, G, T)
        e = R[:, None, :] - BETA_GRID[None, :, None] * r_m[None, None, :]

        lad = np.abs(e).mean(axis=2)
        semi = (np.maximum(-e, 0.0) ** 2).mean(axis=2)
        pinball = (e * (TAU - (e < 0.0))).mean(axis=2)
        k = int(math.ceil((1.0 - ES_ALPHA) * WINDOW))
        loss = -e
        top = np.partition(loss, WINDOW - k, axis=2)[:, :, WINDOW - k:]
        es = top.mean(axis=2)

        betas = [beta_ols] + [BETA_GRID[np.argmin(obj, axis=1)] for obj in (lad, semi, pinball, es)]
        beta = np.clip(np.mean(np.vstack(betas), axis=0), BETA_MIN, BETA_MAX)

        n = len(tickers)
        w_stock = 1.0 / n
        w_spy = -float(beta.sum()) * w_stock
        gross = 1.0 + abs(w_spy)
        scale = MAX_GROSS / gross if gross > MAX_GROSS else 1.0

        out = {t: float(w_stock * scale) for t in tickers}
        out[HEDGE] = float(w_spy * scale)
        return out
