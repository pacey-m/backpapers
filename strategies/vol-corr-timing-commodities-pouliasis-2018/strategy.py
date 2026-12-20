"""Volatility and correlation timing mean-variance allocation with commodity futures.

Paper: Pouliasis, P. K. and Papapostolou, N. C. (2018), "Volatility and
correlation timing: The role of commodities", Journal of Futures Markets
38(11), 1407-1439. doi:10.1002/fut.21939

Rules (meta.json "rules"):
1. Universe: ES=F, ZB=F, GC=F, CL=F. Use daily futures returns computed from
   the back-adjusted closes.
2. Decide on the last session of each week. Weights take effect at the next close.
3. Covariance forecast: take the last 700 sessions of daily returns. Estimate an
   exponentially weighted covariance matrix with decay lambda = 0.97, which
   approximates a conditional-correlation GARCH model. Do not annualise it
   before use; annualise with 252 sessions only for the target-volatility scaling.
4. Expected returns: the constant mean of each asset's daily returns over the
   same 700-session window (the paper assumes a constant mean).
5. Raw weights w = H^-1 mu, where H is the forecast covariance matrix and mu the
   mean vector. If mu'H^-1 mu <= 0, hold zero weights.
6. Scale the weights so the portfolio's forecast annualised volatility is 12%,
   i.e. w = 0.12 * H_ann^-1 mu / sqrt(mu' H_ann^-1 mu). Shorts are allowed.
7. If the sum of absolute weights exceeds 2, scale all weights down
   proportionally so it equals 2. The remainder is held in cash, which earns
   nothing.
8. No stops or filters. The strategy is always invested to some extent. Weights
   are fully recomputed each week.

Implementation notes
* Daily returns are simple returns of the back-adjusted closes; rows with any
  NaN return are dropped. The window is the last 700 returns (lookback = 701
  prices).
* EWMA covariance: the plain weighted sum of outer products of returns demeaned
  by the window's constant mean (rule 4), with weights proportional to
  lambda^age (age 0 = the latest return), normalised to sum to one.
* With H_ann = 252 H, rule 6 reduces to w = 0.12 * x / sqrt(252 * q), where
  x = H^-1 mu (np.linalg.solve) and q = mu'x. A singular matrix, too little
  data or any non-finite value gives zero weights.
* The engine's forced first decision is not a week-end; it is treated like any
  other decision.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["ES=F", "ZB=F", "GC=F", "CL=F"]
WINDOW = 700
LAMBDA = 0.97
TARGET_VOL = 0.12
ANNUAL = 252
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "W"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        zero = {t: 0.0 for t in TICKERS}
        rets = prices[TICKERS].pct_change().dropna(how="any").iloc[-WINDOW:]
        n = len(rets)
        if n < len(TICKERS) + 1:
            return zero
        r = rets.to_numpy(dtype=float)
        if not np.all(np.isfinite(r)):
            return zero

        mu = r.mean(axis=0)
        ages = np.arange(n - 1, -1, -1, dtype=float)  # 0 = latest return
        w_time = LAMBDA ** ages
        w_time = w_time / w_time.sum()
        dev = r - mu
        cov = (dev * w_time[:, None]).T @ dev

        try:
            x = np.linalg.solve(cov, mu)
        except np.linalg.LinAlgError:
            return zero
        q = float(mu @ x)
        if not np.all(np.isfinite(x)) or not math.isfinite(q) or q <= 0.0:
            return zero

        w = TARGET_VOL * x / math.sqrt(ANNUAL * q)
        gross = float(np.abs(w).sum())
        if not math.isfinite(gross):
            return zero
        if gross > MAX_GROSS:
            w = w * (MAX_GROSS / gross)
        return {t: float(w[i]) for i, t in enumerate(TICKERS)}
