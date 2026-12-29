"""Beta-adjusted one-month contrarian spread on S&P 500 stocks.

Paper: Li, B., Qiu, J. and Wu, Y. (2010), "Momentum and seasonality in Chinese
stock markets", Journal of Money, Investment and Banking 17.
The paper studies China A shares; here it is applied to S&P 500 members.

Rules (meta.json "rules"):
1. Universe and data: on the last session of each month, take the S&P 500
   members of that date. Build month-end adjusted closes (last session of each
   calendar month) and simple monthly returns for each member and for SPY, which
   stands for the market. A member is eligible if it has a return for the month
   just ended and at least 22 monthly returns in the estimation window of rule 2.
2. Beta: for each eligible stock, regress its monthly returns on SPY's monthly
   returns with an intercept (OLS), over the most recent 48 monthly returns
   ending with the month just ended, or as many as the supplied history holds,
   using the months where both returns exist.
3. Signal: the stock's return in the month just ended minus its beta times SPY's
   return in that month. The intercept is not subtracted. No day or month is
   skipped.
4. Rank eligible stocks by the risk-adjusted return in ascending order. With N
   eligible stocks and n = floor(N/10), the loser decile is the n lowest and the
   winner decile the n highest.
5. Buy the losers and short the winners, equal-weighted: before scaling, each
   loser has weight +1/n and each winner -1/n. All other stocks have zero.
6. Market hedge: h = minus the sum over held stocks of weight times beta, and
   k = 2 / (2 + |h|). Each loser gets +k/n, each winner -k/n, and SPY gets k*h.
7. Holding period of 1 month: rebalance fully at every month-end, replacing all
   previous positions, with no overlapping portfolios.

Implementation notes
* A month-end close is the value on the last row of each calendar month. Missing
  prices are not filled, so a monthly return exists only if both month-end closes
  exist.
* lookback = 500 sessions, about the most an index universe supports with price
  history from 2016. The window therefore holds about 23-24 monthly returns,
  below the 48-month cap of rule 2.
* The engine's forced initial decision is not a month-end; there the latest close
  stands in for the current month-end close.
* SPY is only the market measure and hedge; it is never ranked.
* Stocks with an undefined beta are dropped. Ties are broken by ticker name.
* With fewer than 20 eligible stocks, all weights are zero.
* k is multiplied by 0.9999 so that floating-point rounding cannot push gross
  exposure above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
BETA_MONTHS = 48
MIN_RETURNS = 22
MIN_STOCKS = 20
DECILES = 10
MAX_GROSS = 2.0
ROUNDING_BUFFER = 0.9999


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = prices.index.to_period("M")
        month_end = prices.loc[~month.duplicated(keep="last")]
        returns = (month_end / month_end.shift(1) - 1.0).iloc[1:].iloc[-BETA_MONTHS:]
        if len(returns) < MIN_RETURNS:
            return {}

        stocks = returns.drop(columns=MARKET)
        y = stocks.to_numpy(dtype=float)
        x = returns[MARKET].to_numpy(dtype=float)[:, None]

        # OLS slope with intercept, per stock, over months where both returns exist.
        valid = np.isfinite(y) & np.isfinite(x)
        count = valid.sum(axis=0)
        divisor = np.maximum(count, 1)
        x_mean = np.where(valid, x, 0.0).sum(axis=0) / divisor
        y_mean = np.where(valid, y, 0.0).sum(axis=0) / divisor
        dx = np.where(valid, x - x_mean, 0.0)
        dy = np.where(valid, y - y_mean, 0.0)
        var = (dx * dx).sum(axis=0)
        cov = (dx * dy).sum(axis=0)
        beta = np.divide(cov, var, out=np.full(var.shape, np.nan), where=var > 0.0)

        signal = y[-1] - beta * x[-1, 0]
        eligible = valid[-1] & (count >= MIN_RETURNS) & np.isfinite(signal)
        names = stocks.columns[eligible]
        if len(names) < MIN_STOCKS:
            return {}

        betas = pd.Series(beta[eligible], index=names)
        ranked = pd.Series(signal[eligible], index=names).sort_index().sort_values(kind="stable")
        n = len(ranked) // DECILES
        losers = ranked.index[:n]
        winners = ranked.index[-n:]

        hedge = float(betas[winners].sum() - betas[losers].sum()) / n
        scale = MAX_GROSS / (MAX_GROSS + abs(hedge)) * ROUNDING_BUFFER

        target = {ticker: float(scale / n) for ticker in losers}
        target.update({ticker: float(-scale / n) for ticker in winners})
        target[MARKET] = float(scale * hedge)
        return target
