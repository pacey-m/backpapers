"""Mean-variance commodity futures timing from basis-based return forecasts.

Paper: Dolatabadi, S., Narayan, P. K., Nielsen, M. O. and Xu, K. (2017),
"Economic significance of commodity return forecasts from the fractionally
cointegrated VAR model", Journal of Futures Markets 38(2), 219-242.
doi:10.1002/fut.21866

Rules (meta.json "rules"):
1. Universe: the 16 futures listed in instruments. Decide daily at each session
   close.
2. For each market i on decision date t, compute daily log returns r of the
   back-adjusted front contract and read its annualised roll yield y (front vs
   next contract).
3. Forecast: using the trailing 500 sessions (minimum 250 observations), fit by
   OLS r_{s+1} = a + b1*r_s + b2*y_s, where y_s is the roll yield on day s (use
   the roll-yield history if the engine provides it; otherwise see notes). The
   forecast for next-day return is mu = a + b1*r_t + b2*y_t.
4. Variance: sigma2 = EWMA variance of daily returns with lambda 0.94 (stand-in
   for the paper's GARCH(1,1)), floored at a small positive number.
5. Raw weight w_i = mu / (gamma * sigma2) with gamma = 6; the risk-free rate is
   set to 0 because cash earns nothing here. Clip w_i to [-0.5, 1.5].
6. Final target weight for market i = w_i / 16, so each market gets 1/16 of NAV
   and gross exposure stays well below 2. Unused capital stays in cash.
7. Trade all markets daily to the targets; the engine applies costs.

Implementation notes
* Roll-yield history: the engine gives only the current day's roll yield
  (ctx.carry); there is no history of it in ``prices``. The extraction notes'
  first fallback (second contract minus front contract in log levels) cannot be
  used: second contracts are not in the universe, and the back-adjusted levels
  of two different tickers are not comparable. So the notes' final fallback is
  applied: the regression is fit on the lagged return only and the roll-yield
  coefficient b2 is fixed at zero, i.e. mu = a + b1*r_t. ctx.carry is therefore
  not used in the forecast (it would enter with a zero coefficient).
* The regression uses the last 500 (r_s, r_{s+1}) pairs in the window; a market
  with fewer than 250 pairs, a missing latest price or non-positive prices gets
  weight 0 that day.
* EWMA variance is the RiskMetrics zero-mean recursion
  sigma2_t = 0.94*sigma2_{t-1} + 0.06*r_t^2, seeded with the first squared
  return of the window, floored at 1e-8. The clip in rule 5 bounds mu/sigma2.
* lookback = 520 sessions (502 prices give the 500 regression pairs).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

REG_WINDOW = 500
MIN_OBS = 250
EWMA_LAMBDA = 0.94
VAR_FLOOR = 1e-8
GAMMA = 6.0
W_MIN = -0.5
W_MAX = 1.5
N_MARKETS = 16


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "HO=F", "RB=F", "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F", "YO=F", "KT=F", "CJ=F",
    ]
    rebalance = "D"
    lookback = 520

    def _market_weight(self, px: pd.Series) -> float:
        if px.empty or pd.isna(px.iloc[-1]):
            return 0.0
        px = px.dropna()
        if (px <= 0).any():
            return 0.0
        r = np.diff(np.log(px.to_numpy(dtype=float)))
        if len(r) < MIN_OBS + 1:
            return 0.0

        # OLS of r_{s+1} on [1, r_s] over the last 500 pairs (b2 fixed at 0).
        x = r[:-1][-REG_WINDOW:]
        y = r[1:][-REG_WINDOW:]
        design = np.column_stack([np.ones(len(x)), x])
        coef, *_ = np.linalg.lstsq(design, y, rcond=None)
        mu = float(coef[0] + coef[1] * r[-1])

        # EWMA variance (lambda 0.94), zero mean.
        sigma2 = float(r[0] ** 2)
        for ret in r[1:]:
            sigma2 = EWMA_LAMBDA * sigma2 + (1.0 - EWMA_LAMBDA) * float(ret) ** 2
        sigma2 = max(sigma2, VAR_FLOOR)

        w = mu / (GAMMA * sigma2)
        if not np.isfinite(w):
            return 0.0
        w = min(max(w, W_MIN), W_MAX)
        return float(w / N_MARKETS)

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            out[t] = self._market_weight(prices[t])
        return out
