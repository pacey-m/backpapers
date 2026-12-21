"""Residual reversal long-short on S&P 500 stocks.

Paper: Jansen, M., Swinkels, L. A. P. and Zhou, W. (2021), "Anomalies in the
China A-share market", Pacific-Basin Finance Journal.
doi:10.1016/j.pacfin.2021.101607

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date. Decisions are made on
   the last session of each month.
2. Take daily simple returns over the last 252 sessions for members that have a
   full price history over that window. Drop the others.
3. Compute the market return each day as the equal-weighted cross-sectional
   mean of the daily returns of those stocks.
4. For each stock, run an OLS regression of its daily return on a constant and
   the market return over the 252 sessions. Compute the daily residuals, which
   include the intercept's contribution of zero.
5. The signal is the sum of the stock's residuals over the latest 21 sessions.
6. Rank stocks by signal. Go long the bottom decile (lowest signal) with equal
   weights totalling +0.5. Short the top decile with equal weights totalling
   -0.5.
7. Gross exposure is 1.0 and net exposure is 0. All other capital stays in
   cash. Rebalance monthly to fresh target weights.

Implementation notes
* 252 daily returns need 253 closes; the window is the last 253 rows. A stock
  qualifies only if all 253 closes are present (no NaN) and all its returns are
  finite.
* Residuals are the standard OLS residuals r - alpha - beta * m (computed in
  closed form, vectorised over stocks). The phrase "intercept's contribution of
  zero" is read as: residuals of an OLS fit with an intercept, which average
  zero over the window.
* Decile size is floor(N / 10), at least 1 (extraction notes). Ties in the
  signal are broken by ticker (alphabetical order, stable sort).
* If fewer than 50 stocks qualify (extraction notes), the rebalance is skipped
  and positions are kept (return None).
* The engine's forced first decision is not a month-end; the rule is applied
  there to the latest close as usual.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RET_DAYS = 252
SIGNAL_DAYS = 21
MIN_STOCKS = 50
LONG_TOTAL = 0.5
SHORT_TOTAL = -0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < RET_DAYS + 1:
            return None
        window = prices.iloc[-(RET_DAYS + 1):]
        window = window.loc[:, window.notna().all()]
        rets = window.pct_change().iloc[1:]
        rets = rets.loc[:, np.isfinite(rets.to_numpy()).all(axis=0)]
        if rets.shape[1] < MIN_STOCKS:
            return None

        r = rets.to_numpy(dtype=float)
        m = r.mean(axis=1)
        mc = m - m.mean()
        var_m = float((mc ** 2).sum())
        if var_m <= 0.0:
            return None
        rc = r - r.mean(axis=0)
        beta = (rc * mc[:, None]).sum(axis=0) / var_m
        resid = rc - np.outer(mc, beta)  # = r - alpha - beta * m
        signal = pd.Series(resid[-SIGNAL_DAYS:].sum(axis=0), index=rets.columns)

        ordered = signal.sort_index().sort_values(kind="mergesort")
        n = len(ordered)
        k = max(n // 10, 1)
        longs = list(ordered.index[:k])
        shorts = list(ordered.index[-k:])

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = float(LONG_TOTAL / k)
        for t in shorts:
            out[str(t)] = float(SHORT_TOTAL / k)
        return out
