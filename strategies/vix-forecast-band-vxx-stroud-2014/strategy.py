"""VIX vs model volatility forecast mean reversion in VXX.

Paper: Stroud, J. and Johannes, M. S. (2014), "Bayesian Modeling and
Forecasting of 24-Hour High-Frequency Volatility", Journal of the American
Statistical Association. doi:10.1080/01621459.2014.937003

Rules (meta.json "rules"):
1. Each day, compute SPY daily log returns. Compute an EWMA of squared returns
   with decay lambda = 0.5^(1/25), i.e. a 25-session half-life, seeded over the
   first 60 sessions of the window.
2. Forecast volatility F = 100 * sqrt(252 * EWMA variance). Ratio
   r = ^VIX close / F.
3. Using the last 500 sessions of r, compute the 10th percentile, the median
   and the 90th percentile.
4. If flat and r > the 90th percentile, enter short VXX at -0.5 NAV. If flat
   and r < the 10th percentile, enter long VXX at +0.5 NAV.
5. While short, exit to cash when r falls to or below the median. While long,
   exit to cash when r rises to or above the median. Otherwise leave the
   position unchanged.
6. Weight on ^VIX and SPY is always 0. Cash earns nothing. Decisions are made
   at the close and trades execute at the next session's close.

Implementation notes
* Rows with a missing price for any of the three tickers are dropped first.
* Seeding: the EWMA variance starts as the mean of the first 60 squared log
  returns in the window; from the 61st return on it follows
  v_t = lambda * v_{t-1} + (1 - lambda) * ret_t^2. The ratio r is defined from
  the seed point onward. Because the seed depends on the window start, the
  forecast is computed afresh on each call from the window passed in.
* The percentiles use the last 500 values of r, today's value included
  (pandas' default linear interpolation). If fewer than 500 values of r are
  available, or F is not positive, nothing is changed (return None).
* lookback = 600 rows gives 599 returns and 540 ratio values, so 500 are
  always available on a full window.
* The current position is read from ctx.holdings; on days when no entry or
  exit fires the strategy returns None so the position is not rebalanced.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HALF_LIFE = 25
LAMBDA = 0.5 ** (1.0 / HALF_LIFE)
SEED = 60
PCT_WINDOW = 500
LOW_Q = 0.10
HIGH_Q = 0.90
SIZE = 0.5
TRADED = "VXX"


class Strategy(BaseStrategy):
    universe = ["^VIX", "SPY", "VXX"]
    rebalance = "D"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        data = prices[["^VIX", "SPY", "VXX"]].dropna()
        rets = np.log(data["SPY"]).diff().iloc[1:].to_numpy()
        vix = data["^VIX"].iloc[1:].to_numpy()
        if len(rets) < SEED:
            return None

        sq = rets ** 2
        var = np.full(len(sq), np.nan)
        var[SEED - 1] = sq[:SEED].mean()
        for i in range(SEED, len(sq)):
            var[i] = LAMBDA * var[i - 1] + (1.0 - LAMBDA) * sq[i]

        forecast = 100.0 * np.sqrt(252.0 * var[SEED - 1:])
        if not np.all(np.isfinite(forecast)) or np.any(forecast <= 0.0):
            return None
        ratio = pd.Series(vix[SEED - 1:] / forecast)
        if len(ratio) < PCT_WINDOW:
            return None

        recent = ratio.iloc[-PCT_WINDOW:]
        r = float(recent.iloc[-1])
        low = float(recent.quantile(LOW_Q))
        mid = float(recent.quantile(0.5))
        high = float(recent.quantile(HIGH_Q))

        position = float(ctx.holdings.get(TRADED, 0.0))
        if position < 0.0:
            return {TRADED: 0.0} if r <= mid else None
        if position > 0.0:
            return {TRADED: 0.0} if r >= mid else None
        if r > high:
            return {TRADED: -SIZE}
        if r < low:
            return {TRADED: SIZE}
        return None
