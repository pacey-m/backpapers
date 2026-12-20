"""Country ETF predictive regression timing (price-valuation proxy).

Paper: Giot, P. and Petitjean, M. J. K. (2010), "On the statistical and
economic performance of stock return predictive regression models: an
international perspective", Quantitative Finance. doi:10.1080/14697680903468971

Rules (meta.json "rules"):
1. Universe: 10 country ETFs, each with a 10% slice of NAV.
2. At each month-end, for each ETF, compute x_t = ln(P_t / mean of the last 252
   daily closes), using daily closes in the available history window.
3. Compute y_t = the next 21-session log return, for every past session t at
   least 21 sessions old in the window and with a 252-session lookback available.
4. Estimate an OLS regression y = a + b*x on those past observations (the
   overlapping observations are used as is).
5. Forecast = a + b*x_now. If the forecast is greater than 0, hold the ETF's 10%
   slice long; otherwise hold cash for that slice (zero weight).
6. Weights are long-only, with no leverage; gross exposure is at most 100%. The
   strategy is expected to be out of a given country roughly a third to half of
   the time.

Implementation notes
* "Mean of the last 252 daily closes" includes P_t itself (a 252-row rolling
  mean ending at t), so x_t needs 252 closes ending at t.
* y_t = ln(P_{t+21}) - ln(P_t); only sessions whose t+21 close is at or before
  the decision date are used, so every target is already realised.
* lookback = 700 sessions gives about 428 regression observations.
* Per the extraction notes, an ETF with fewer than 100 usable observations, a
  degenerate regressor (zero variance) or a missing current x gets zero weight.
* The engine's forced first decision (not a month-end) uses the latest close.
* Uninvested slices sit in cash, which earns nothing.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MA_WINDOW = 252
HORIZON = 21
MIN_OBS = 100
SLICE = 0.10


class Strategy(BaseStrategy):
    universe = ["SPY", "EWJ", "EWG", "EWU", "EWC", "EWQ", "EWI", "EWL", "EWN", "EWA"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            p = prices[t].dropna()
            p = p[p > 0]
            out[t] = SLICE if self._forecast(p) > 0.0 else 0.0
        return out

    @staticmethod
    def _forecast(p: pd.Series) -> float:
        if len(p) < MA_WINDOW + HORIZON + 1:
            return -math.inf
        log_p = np.log(p)
        x = log_p - np.log(p.rolling(MA_WINDOW).mean())
        y = log_p.shift(-HORIZON) - log_p
        x_now = float(x.iloc[-1])
        data = pd.DataFrame({"x": x, "y": y}).dropna()
        if len(data) < MIN_OBS or not math.isfinite(x_now):
            return -math.inf
        xs = data["x"].to_numpy(dtype=float)
        ys = data["y"].to_numpy(dtype=float)
        x_mean = xs.mean()
        y_mean = ys.mean()
        var_x = float(((xs - x_mean) ** 2).sum())
        if var_x <= 0.0:
            return -math.inf
        b = float(((xs - x_mean) * (ys - y_mean)).sum()) / var_x
        a = y_mean - b * x_mean
        forecast = a + b * x_now
        return forecast if math.isfinite(forecast) else -math.inf
