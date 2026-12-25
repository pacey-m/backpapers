"""Idiosyncratic volatility as arbitrage risk (long calm, short noisy stocks).

Paper: Ali, A., Hwang, L.-S. and Trombley, M. A. (2003), "Arbitrage risk and the
book-to-market anomaly", Journal of Financial Economics 69(2), 355-373.
doi:10.1016/s0304-405x(03)00116-8

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members as of that date.
   SPY is the market proxy and is excluded from the ranking.
2. Compute simple daily returns from adjusted closes. For each member, use the
   last 252 daily returns up to and including the decision date.
3. For each member, run an ordinary least squares regression with an intercept
   of its daily returns on SPY's daily returns, using only the days where both
   returns exist. Require at least 200 such days, otherwise exclude the stock.
4. The stock's idiosyncratic volatility is the standard deviation of the
   regression residuals. Also exclude stocks with no price on the decision date.
5. Rank the eligible stocks by idiosyncratic volatility. Let n be the number of
   eligible stocks divided by 5, rounded down.
6. Go long the n stocks with the lowest idiosyncratic volatility, equally
   weighted, with a total weight of +0.5 (each +0.5/n).
7. Go short the n stocks with the highest idiosyncratic volatility, equally
   weighted, with a total weight of -0.5 (each -0.5/n).
8. All other stocks and SPY have zero weight. Positions are reset to these
   weights at every month-end.

Implementation notes
* lookback = 253 closes give the 252 daily returns.
* Missing prices are not forward-filled: a return exists only if both
  consecutive closes exist.
* The residual standard deviation uses ddof=1.
* Ties in idiosyncratic volatility are ordered by ticker name.
* If n is 0, nothing is held.
* The engine's one forced initial decision is not a month-end; the same rules
  are applied to the data available on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
RETURN_WINDOW = 252
MIN_OBS = 200
BUCKETS = 5
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = RETURN_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = (prices / prices.shift(1) - 1.0).iloc[-RETURN_WINDOW:]
        members = [t for t in prices.columns if t != MARKET]

        stock = returns[members].to_numpy(dtype=float)
        market = returns[MARKET].to_numpy(dtype=float)[:, None]
        valid = np.isfinite(stock) & np.isfinite(market)
        count = valid.sum(axis=0)
        priced_today = prices[members].iloc[-1].notna().to_numpy()
        eligible = (count >= MIN_OBS) & priced_today

        names = [t for t, ok in zip(members, eligible) if ok]
        n = len(names) // BUCKETS
        if n == 0:
            return {}

        valid = valid[:, eligible]
        count = count[eligible]
        y = np.where(valid, stock[:, eligible], 0.0)
        x = np.where(valid, market, 0.0)

        # OLS with an intercept, each stock on its own set of common days.
        x_dev = np.where(valid, x - x.sum(axis=0) / count, 0.0)
        y_dev = np.where(valid, y - y.sum(axis=0) / count, 0.0)
        sxx = (x_dev ** 2).sum(axis=0)
        sxy = (x_dev * y_dev).sum(axis=0)
        beta = np.divide(sxy, sxx, out=np.zeros_like(sxy), where=sxx > 0.0)
        residual = y_dev - beta * x_dev
        ivol = np.sqrt((residual ** 2).sum(axis=0) / (count - 1))

        ranked = pd.Series(ivol, index=names).sort_index().sort_values(kind="stable")
        weight = SIDE_WEIGHT / n
        targets = {t: float(weight) for t in ranked.index[:n]}
        targets.update({t: float(-weight) for t in ranked.index[-n:]})
        return targets
