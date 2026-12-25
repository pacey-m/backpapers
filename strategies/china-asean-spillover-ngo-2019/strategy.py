"""China lead-lag spillover into Southeast Asian stock markets.

Paper: Ngô Thái Hưng (2019), "Return and volatility spillover across equity
markets between China and Southeast Asian countries", Journal of Economics,
Finance and Administrative Science. doi:10.1108/jefas-10-2018-0106

Rules (meta.json "rules"):
1. Compute daily simple returns from adjusted closes for ASHR (China, used only
   as a signal; its weight is always 0) and for VNM, THD, EWS and EWM.
2. On every session t, run a separate ordinary least squares regression for each
   of the four traded ETFs i over the most recent 250 completed observations.
   The dependent variable is the ETF's one-session return on session s. The
   regressors are a constant, the ETF's own return on session s-2 and ASHR's
   return on session s-2. All observations use s no later than t.
3. The two-session gap matches execution: a decision made at the close of t is
   traded at the close of t+1, so the first return it can earn is that of
   session t+2.
4. Forecast each ETF's return for session t+2 by applying the fitted
   coefficients to a constant, the ETF's return on session t and ASHR's return
   on session t.
5. Set the ETF's weight to +0.25 if the forecast is above zero, -0.25 if it is
   below zero, and 0 if it is exactly zero or cannot be computed. Gross exposure
   is therefore at most 1.
6. Rebalance daily to these target weights. Uninvested capital stays in cash.

Implementation notes
* An observation s is "completed" when r_i[s], r_i[s-2] and r_ASHR[s-2] are all
  present. The latest 250 such rows ending at or before t are used. With fewer
  than 250, the ETF gets weight 0.
* Missing prices are not forward-filled, so they never create zero returns. If
  the ETF's or ASHR's return on session t is missing, the forecast cannot be
  computed and the weight is 0.
* lookback = 280 sessions: 253 prices give the 250 observations, and the rest is
  a margin for rows with missing values.
* The full target weights are returned on every session, ASHR included at 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "ASHR"
TRADED = ["VNM", "THD", "EWS", "EWM"]
WINDOW = 250
LAG = 2
POSITION = 0.25


class Strategy(BaseStrategy):
    universe = ["ASHR", "VNM", "THD", "EWS", "EWM"]
    rebalance = "D"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices / prices.shift(1) - 1.0
        china = returns[SIGNAL]
        target = {SIGNAL: 0.0}
        for ticker in TRADED:
            target[ticker] = self._position(returns[ticker], china)
        return target

    def _position(self, own: pd.Series, china: pd.Series) -> float:
        sample = pd.DataFrame(
            {"y": own, "own_lag": own.shift(LAG), "china_lag": china.shift(LAG)}
        ).dropna()
        if len(sample) < WINDOW:
            return 0.0
        sample = sample.iloc[-WINDOW:]

        latest = np.array([1.0, float(own.iloc[-1]), float(china.iloc[-1])])
        if not np.isfinite(latest).all():
            return 0.0

        x = np.column_stack(
            [
                np.ones(WINDOW),
                sample["own_lag"].to_numpy(dtype=float),
                sample["china_lag"].to_numpy(dtype=float),
            ]
        )
        y = sample["y"].to_numpy(dtype=float)
        if not (np.isfinite(x).all() and np.isfinite(y).all()):
            return 0.0

        coef = np.linalg.lstsq(x, y, rcond=None)[0]
        forecast = float(latest @ coef)
        if forecast > 0.0:
            return POSITION
        if forecast < 0.0:
            return -POSITION
        return 0.0
