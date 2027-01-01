"""Betting against beta: rank-weighted, beta-neutral S&P 500 stocks.

Paper: Frazzini, A. and Pedersen, L. H. (2014), "Betting against beta",
Journal of Financial Economics 111(1), 1-25. doi:10.1016/j.jfineco.2013.10.005

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members on that date. The
   market is SPY. SPY only measures the market and its weight is always 0.
2. For each member, use the daily simple returns of the last 252 sessions, up to
   and including the decision date. A stock needs at least 200 valid daily
   observations in this window, otherwise it is left out that month. Raw returns
   are used, without subtracting a risk-free rate (our choice).
3. For each stock, run one least-squares regression with an intercept of its
   daily return on the SPY return of the same day and of each of the 5 previous
   sessions. The raw beta is the sum of the six slope coefficients.
4. Shrink each raw beta halfway towards one: beta = 0.5 x raw beta + 0.5.
5. Rank all eligible stocks by shrunk beta in ascending order (rank 1 = lowest,
   average ranks for ties). Stocks with a rank below the average rank form the
   low-beta portfolio, and stocks with a rank above the average rank form the
   high-beta portfolio.
6. Within each portfolio, weight each stock in proportion to the absolute
   distance of its rank from the average rank, so the most extreme betas weigh
   most (our choice of the exact rank-weighting formula). Normalise each
   portfolio's weights to sum to 1. The portfolios are rebuilt every month.
7. Compute each portfolio's beta as the weighted average of its stocks' shrunk
   betas (bL for low, bH for high). Scale each portfolio to a beta of one:
   multiply the low-beta weights by 1/bL and the high-beta weights by 1/bH.
8. Go long the scaled low-beta portfolio and short the scaled high-beta
   portfolio. This gives more dollars long than short and an expected market
   beta of zero.
9. If the gross exposure 1/bL + 1/bH is above 2, multiply all weights by
   2 / (1/bL + 1/bH), which keeps the beta at zero (our choice, forced by the
   leverage limit). Hold the positions until the next month-end rebalance.

Implementation notes
* lookback = 258 closes: 252 stock returns plus 5 earlier SPY returns for the
  lags. Missing prices are not forward-filled: a return exists only if both
  closes exist, and an observation counts only if the stock return and all six
  SPY returns exist.
* Only stocks with a price on the decision date are eligible. Stocks with
  complete data are regressed together, the others one at a time.
* Safeguards from the extraction step: all weights are zero if fewer than 100
  stocks are eligible or if bL or bH is not positive.
* A stock whose rank equals the average rank gets weight 0.
* The gross cap is applied at 2 minus 1e-9, so that floating-point rounding
  cannot push the gross exposure above 2.
* The engine's forced initial decision is not a month-end; the same calculation
  is applied on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
RETURN_DAYS = 252
MARKET_LAGS = 5
CLOSES = RETURN_DAYS + MARKET_LAGS + 1
MIN_OBS = 200
MIN_STOCKS = 100
SHRINK = 0.5
GROSS_CAP = 2.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns:
            return {}
        beta = self._shrunk_betas(prices.iloc[-CLOSES:])
        if len(beta) < MIN_STOCKS:
            return {}

        rank = beta.rank(method="average")
        distance = rank - rank.mean()
        low = -distance[distance < 0]
        low = low / low.sum()
        high = distance[distance > 0]
        high = high / high.sum()

        beta_low = float((low * beta[low.index]).sum())
        beta_high = float((high * beta[high.index]).sum())
        if not (beta_low > 0.0 and beta_high > 0.0):
            return {}

        gross = 1.0 / beta_low + 1.0 / beta_high
        scale = GROSS_CAP / gross if gross > GROSS_CAP else 1.0
        longs = low * (scale / beta_low)
        shorts = high * (-scale / beta_high)
        return {t: float(w) for t, w in pd.concat([longs, shorts]).items()}

    def _shrunk_betas(self, closes: pd.DataFrame) -> pd.Series:
        """Shrunk sum-of-slopes beta of every eligible stock."""
        returns = (closes / closes.shift(1) - 1.0).iloc[1:]
        market = returns[MARKET]
        lags = pd.concat(
            [market.shift(k) for k in range(MARKET_LAGS + 1)], axis=1
        ).iloc[-RETURN_DAYS:].to_numpy(dtype=float)

        last = closes.iloc[-1]
        names = [t for t in closes.columns if t != MARKET and pd.notna(last[t])]
        stock = returns[names].iloc[-RETURN_DAYS:].to_numpy(dtype=float)

        market_ok = np.isfinite(lags).all(axis=1)
        x = np.column_stack([np.ones(int(market_ok.sum())), lags[market_ok]])
        y = stock[market_ok]
        valid = np.isfinite(y)
        counts = valid.sum(axis=0)

        raw = np.full(len(names), np.nan)
        enough = counts >= MIN_OBS
        complete = enough & (counts == len(x))
        if complete.any():
            coef = np.linalg.lstsq(x, y[:, complete], rcond=None)[0]
            raw[complete] = coef[1:].sum(axis=0)
        for i in np.flatnonzero(enough & ~complete):
            rows = valid[:, i]
            coef = np.linalg.lstsq(x[rows], y[rows, i], rcond=None)[0]
            raw[i] = coef[1:].sum()

        return (SHRINK * pd.Series(raw, index=names, dtype=float) + (1.0 - SHRINK)).dropna()
