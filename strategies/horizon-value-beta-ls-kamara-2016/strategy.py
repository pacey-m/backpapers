"""Intermediate-horizon value-beta long-short.

Paper: Kamara, A., Korajczyk, R. A., Lou, X. and Sadka, R. (2016), "Horizon
Pricing", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109016000685

Rules (meta.json "rules"):
1. Value factor: daily return of IWD minus daily return of IWF. Cumulate it to
   get a factor price series.
2. At each month-end, take the last 500 sessions of closes for the current
   S&P 500 members that have a full history over the window, and for IWD and IWF.
3. Intermediate horizon returns: for each stock and for the factor, compute
   overlapping 21-session returns, sampled every 5 sessions across the window
   (about 95 observations).
4. Estimate each stock's value beta as the OLS slope of its 21-session returns
   on the factor's 21-session returns, with an intercept.
5. Rank stocks by value beta. Go long the top quintile with equal weights
   totalling +1.0. Go short the bottom quintile with equal weights totalling
   -1.0. Gross exposure is 2.
6. Hold until the next month-end rebalance. IWD and IWF always have weight 0.

Implementation notes
* The factor price is the cumulative product of (1 + r_IWD - r_IWF), starting
  at 1 on the first session of the window.
* 21-session returns end on the decision date and step back every 5 sessions
  (end rows t, t-5, t-10, ...) while a full 21-session return fits in the
  window; the same rows are used for stocks and factor (96 with 500 rows).
* "Full history" = a positive, non-NaN close on every row of the window; other
  stocks are dropped.
* Quintile size = floor(number of qualifying stocks / 5) on each side. Ties in
  beta are broken by ticker.
* If fewer than 50 stocks qualify, or the factor cannot be computed (missing
  IWD/IWF prices or zero factor variance), the prior weights are kept (None).
* The forced first decision (not a month-end) uses the same rules.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
HORIZON = 21
STEP = 5
QUANTILE = 5
MIN_STOCKS = 50
FACTOR_LONG = "IWD"
FACTOR_SHORT = "IWF"


class Strategy(BaseStrategy):
    universe = ["SP500", "IWD", "IWF"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        window = prices.iloc[-WINDOW:]
        if len(window) <= HORIZON:
            return None
        if FACTOR_LONG not in window.columns or FACTOR_SHORT not in window.columns:
            return None
        etf = window[[FACTOR_LONG, FACTOR_SHORT]]
        if etf.isna().to_numpy().any() or (etf <= 0).to_numpy().any():
            return None

        # Rule 1: factor price series.
        r = (etf[FACTOR_LONG].pct_change() - etf[FACTOR_SHORT].pct_change()).fillna(0.0)
        factor_price = (1.0 + r).cumprod().to_numpy(dtype=float)

        # Rule 2: stocks with a full history over the window.
        stocks = window.drop(columns=[FACTOR_LONG, FACTOR_SHORT])
        full = stocks.notna().all() & (stocks > 0).all()
        stocks = stocks.loc[:, full]
        if stocks.shape[1] < MIN_STOCKS:
            return None

        # Rule 3: overlapping 21-session returns sampled every 5 sessions.
        last = len(window) - 1
        ends = np.arange(last, HORIZON - 1, -STEP)[::-1]
        starts = ends - HORIZON
        vals = stocks.to_numpy(dtype=float)
        y = vals[ends] / vals[starts] - 1.0
        x = factor_price[ends] / factor_price[starts] - 1.0

        # Rule 4: OLS slope with intercept.
        xd = x - x.mean()
        var_x = float((xd ** 2).sum())
        if not np.isfinite(var_x) or var_x <= 0.0:
            return None
        yd = y - y.mean(axis=0)
        beta = pd.Series((xd[:, None] * yd).sum(axis=0) / var_x, index=stocks.columns)
        beta = beta[np.isfinite(beta.to_numpy())]
        if len(beta) < MIN_STOCKS:
            return None

        # Rule 5: quintile long-short, ties broken by ticker.
        ranked = (
            pd.DataFrame({"beta": beta.to_numpy(), "ticker": beta.index})
            .sort_values(["beta", "ticker"], ascending=[False, True])
        )
        n = len(ranked) // QUANTILE
        if n == 0:
            return None
        longs = list(ranked["ticker"].iloc[:n])
        shorts = list(ranked["ticker"].iloc[-n:])

        # Rule 6: IWD and IWF always 0.
        out: dict[str, float] = {FACTOR_LONG: 0.0, FACTOR_SHORT: 0.0}
        for t in longs:
            out[str(t)] = 1.0 / n
        for t in shorts:
            out[str(t)] = -1.0 / n
        return out
