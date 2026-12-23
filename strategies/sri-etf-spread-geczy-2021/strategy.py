"""SRI equity ETF minus market, beta-hedged spread.

Paper: Geczy, C. C., Stambaugh, R. F. and Levin, D. (2021), "Investing in
Socially Responsible Mutual Funds", The Review of Asset Pricing Studies.
doi:10.1093/rapstu/raab004

Rules (meta.json "rules"):
1. Instruments: DSI (SRI ETF) and SPY (market).
2. At each month-end, estimate beta as the OLS slope of DSI daily returns on
   SPY daily returns over the last 252 sessions. Clip beta to the range
   [0.5, 1.5].
3. Target weights: DSI = +0.5, SPY = -0.5 * beta. Gross exposure is at most
   1.25 and the remainder stays in cash earning nothing.
4. Hold until the next month-end, then re-estimate and rebalance. Trades
   execute at the next session close.

Implementation notes
* 252 daily returns need 253 closes; lookback = 260 leaves room. If fewer than
  252 valid return pairs are available (or SPY's return variance is zero), the
  strategy holds no position, as the extraction notes specify.
* OLS slope = cov(DSI, SPY) / var(SPY), both with the same degrees of freedom.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest 252 sessions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
BETA_MIN = 0.5
BETA_MAX = 1.5
BASE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["DSI", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = prices[["DSI", "SPY"]].pct_change().iloc[1:].dropna()
        if len(rets) < WINDOW:
            return {}
        window = rets.iloc[-WINDOW:]
        x = window["SPY"].to_numpy(dtype=float)
        y = window["DSI"].to_numpy(dtype=float)
        x_dev = x - x.mean()
        var_x = float(np.dot(x_dev, x_dev))
        if not np.isfinite(var_x) or var_x <= 0.0:
            return {}
        beta = float(np.dot(x_dev, y - y.mean())) / var_x
        if not np.isfinite(beta):
            return {}
        beta = min(max(beta, BETA_MIN), BETA_MAX)
        return {"DSI": BASE_WEIGHT, "SPY": -BASE_WEIGHT * beta}
