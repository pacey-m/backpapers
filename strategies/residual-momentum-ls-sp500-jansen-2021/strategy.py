"""Residual momentum long-short on S&P 500 members.

Paper: Jansen, M., Swinkels, L. A. P. and Zhou, W. (2021), "Anomalies in the
China A-share market", Pacific-Basin Finance Journal.
doi:10.1016/j.pacfin.2021.101607 (tested here out of sample on US large caps).

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Rebalance on the last
   session of each month.
2. Use daily simple returns. The market proxy is the equal-weighted mean daily
   return of the current members.
3. For each stock with a full 500-session history, regress its daily returns on
   the market proxy over the last 500 sessions (OLS with intercept) to get beta.
4. Daily residual = stock return minus beta times market return. The intercept
   is not subtracted.
5. Signal = sum of daily residuals over sessions t-252 to t-21 (skipping the
   latest ~month), divided by the standard deviation of those residuals.
6. Rank stocks by signal. Go long the top decile with equal weights summing to
   +1.0, and short the bottom decile with equal weights summing to -1.0 (gross
   exposure 2).
7. Hold until the next month-end rebalance. No cash is invested beyond these
   weights.

Implementation notes
* lookback = 500 rows (the index universe's price-history limit), so the
  "500-session" window is 500 prices, giving 499 daily returns for the beta
  regression. A stock qualifies only if it has a price on all 500 rows.
* The market proxy on each day is the mean return of all current members with
  a return that day (NaNs skipped), whether or not they qualify themselves.
* Beta = cov(stock, market) / var(market) over the 499 returns (the OLS slope
  with an intercept).
* Sessions t-252 to t-21 are the daily returns dated 252 down to 21 sessions
  before the decision date, inclusive (232 returns). Std uses ddof=1; a stock
  with zero or non-finite std / signal is dropped.
* If fewer than 50 stocks qualify, return None (no change). Decile size is
  floor(N / 10). Ties are broken by ticker name.
* Each leg's weights are scaled by (1 - 1e-12) so that floating-point rounding
  can never push gross exposure above the 2.0 limit.
* The forced first decision is not a month-end; it applies the same rules.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK = 500
SKIP = 21
FORMATION_START = 252
MIN_STOCKS = 50
LEG_GROSS = 1.0
SAFETY = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < LOOKBACK:
            return None
        window = prices.iloc[-LOOKBACK:]
        rets = (window / window.shift(1) - 1.0).iloc[1:]
        market = rets.mean(axis=1, skipna=True)

        eligible = [c for c in window.columns if bool(window[c].notna().all())]
        if len(eligible) < MIN_STOCKS or bool(market.isna().any()):
            return None

        r = rets[eligible].to_numpy(dtype=float)
        m = market.to_numpy(dtype=float)
        mc = m - m.mean()
        var_m = float((mc ** 2).sum())
        if var_m <= 0.0:
            return None
        beta = ((r - r.mean(axis=0)) * mc[:, None]).sum(axis=0) / var_m
        resid = r - m[:, None] * beta[None, :]

        form = resid[-(FORMATION_START + 1):-SKIP]
        total = form.sum(axis=0)
        sd = form.std(axis=0, ddof=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            signal = total / sd

        table = pd.DataFrame({"ticker": eligible, "signal": signal})
        table = table[np.isfinite(table["signal"]) & (sd > 0.0)]
        n_stocks = len(table)
        if n_stocks < MIN_STOCKS:
            return None
        n = int(math.floor(n_stocks / 10))
        if n < 1:
            return None

        longs = table.sort_values(["signal", "ticker"], ascending=[False, True])["ticker"].iloc[:n]
        shorts = table.sort_values(["signal", "ticker"], ascending=[True, True])["ticker"].iloc[:n]

        w = LEG_GROSS / n * SAFETY
        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = float(w)
        for t in shorts:
            out[str(t)] = float(-w)
        return out
