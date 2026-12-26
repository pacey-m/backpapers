"""Single Index Model stock selection, market-hedged.

Paper: Sadhana S U and Manoj Kumara N V. (2026), "Risk-Return Analysis for
Investment Opportunities in the Automobile Sector", Zenodo.
doi:10.5281/zenodo.25593837

Rules (meta.json "rules"):
1. Decide on the last session of each month.
2. Take the last 24 month-end adjusted closes (the current one and the 23 before
   it) and compute 23 simple monthly returns for every current S&P 500 member,
   for SPY (the market) and for BIL (the risk-free proxy). Only members with a
   price at all 24 month-ends are eligible.
3. Let Rf be the mean monthly return of BIL over the window. For each eligible
   stock, regress its monthly returns on SPY's monthly returns by ordinary least
   squares to get beta, and take the residual variance (sum of squared residuals
   divided by the number of observations minus 2). Let Ri be the stock's
   arithmetic mean monthly return and Vm the sample variance of SPY's monthly
   returns.
4. Keep only stocks with beta > 0, residual variance > 0 and Ri > Rf. Compute
   each one's excess return to beta, ERB = (Ri - Rf) / beta, and sort from
   highest to lowest.
5. Going down the sorted list, compute for the first k stocks:
   Ck = Vm * sum((Ri - Rf) * beta / residual variance)
   / (1 + Vm * sum(beta^2 / residual variance)).
6. The cut-off C* is the Ck of the last stock in the sorted list whose ERB is
   greater than its own Ck. The selected stocks are that stock and all those
   ranked above it.
7. For each selected stock compute Z = (beta / residual variance) * (ERB - C*).
   Its long weight is Z divided by the sum of Z over the selected stocks, so the
   long side totals 100% of NAV. There is no short selling of stocks.
8. Hedge: compute the portfolio beta as the weighted sum of the selected stocks'
   betas and short SPY with a weight equal to that beta, capped at 100% of NAV.
   Gross exposure therefore never exceeds 2.
9. BIL always has weight 0. If no stock qualifies, hold no positions. Hold the
   weights until the next month-end decision.

Implementation notes
* A month-end close is the close on the last session of each calendar month in
  the window; the decision date is the current month-end. (On the engine's forced
  initial decision, which is not a month-end, the latest close stands in for it.)
* A stock without a price on any of those 24 sessions is dropped; nothing is
  forward-filled. If SPY or BIL lack 24 month-end closes, nothing is held.
* Beta uses the sample covariance and variance (ddof=1).
* Stocks with equal ERB are ranked by ticker.
* lookback = 490 sessions always reaches back to the month-end 23 months before
  the current one.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
RISK_FREE = "BIL"
MONTH_ENDS = 24
MAX_HEDGE = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "BIL"]
    rebalance = "M"
    lookback = 490

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).tail(1).iloc[-MONTH_ENDS:]
        if len(month_end) < MONTH_ENDS or month_end[[MARKET, RISK_FREE]].isna().any().any():
            return {}

        stocks = sorted(c for c in month_end.columns if c not in (MARKET, RISK_FREE))
        closes = month_end[stocks].dropna(axis=1)
        if closes.shape[1] == 0:
            return {}

        values = closes.to_numpy(dtype=float)
        returns = values[1:] / values[:-1] - 1.0
        market_px = month_end[MARKET].to_numpy(dtype=float)
        market = market_px[1:] / market_px[:-1] - 1.0
        bill_px = month_end[RISK_FREE].to_numpy(dtype=float)
        risk_free = float(np.mean(bill_px[1:] / bill_px[:-1] - 1.0))

        # OLS of each stock's returns on the market's returns.
        n_obs = len(market)
        market_dev = market - market.mean()
        market_var = float((market_dev ** 2).sum()) / (n_obs - 1)
        if market_var <= 0.0:
            return {}
        mean = returns.mean(axis=0)
        stock_dev = returns - mean
        beta = (market_dev[:, None] * stock_dev).sum(axis=0) / (n_obs - 1) / market_var
        residuals = stock_dev - market_dev[:, None] * beta
        residual_var = (residuals ** 2).sum(axis=0) / (n_obs - 2)
        excess = mean - risk_free

        keep = (beta > 0.0) & (residual_var > 0.0) & (excess > 0.0)
        if not keep.any():
            return {}
        names = closes.columns.to_numpy()[keep]
        beta, residual_var, excess = beta[keep], residual_var[keep], excess[keep]

        # Rank by excess return to beta, then find the cut-off rate C*.
        erb = excess / beta
        order = np.argsort(-erb, kind="stable")
        names, beta, residual_var = names[order], beta[order], residual_var[order]
        excess, erb = excess[order], erb[order]
        cut = (market_var * np.cumsum(excess * beta / residual_var)) / (
            1.0 + market_var * np.cumsum(beta ** 2 / residual_var)
        )
        above = np.flatnonzero(erb > cut)
        if len(above) == 0:
            return {}
        last = int(above[-1])
        count = last + 1

        z = beta[:count] / residual_var[:count] * (erb[:count] - cut[last])
        total = float(z.sum())
        if total <= 0.0:
            return {}
        long_weights = z / total

        portfolio_beta = float((long_weights * beta[:count]).sum())
        target = {str(t): float(w) for t, w in zip(names[:count], long_weights)}
        target[MARKET] = -min(portfolio_beta, MAX_HEDGE)
        return target
