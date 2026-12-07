"""Rolling AR(1) long-or-cash timing on the CSI 300 (via ASHR).

Paper: Jiang, X. (2026), "A Backtesting Experiment of the Workingness of an
AR (1) Trading Strategy on the CSI 300", Advances in Economics Management and
Political Sciences, 148-157. doi:10.54254/2754-1169/2026.ab39232

Rules (meta.json "rules"):
1. Universe: ASHR only. The strategy decides after every session's close
   (daily rebalancing).
2. Compute daily log returns r_t = ln(P_t / P_{t-1}) from ASHR adjusted closes.
3. On each decision date, take the most recent 251 log returns, ending with
   today's return. Form 250 pairs (r_{s-1}, r_s) and estimate
   r_s = a + b * r_{s-1} by ordinary least squares with an intercept.
4. Forecast tomorrow's return as f = a + b * r_today, where r_today is the
   latest log return.
5. If f > 0, set the target weight of ASHR to 1.0 (100% of NAV, long). If
   f <= 0, set the weight to 0 and hold the whole portfolio in cash, which
   earns nothing.
6. Re-estimate the regression from scratch every day on the rolling 250-pair
   window. No leverage and no shorting.

Implementation notes
* The last 252 closes give the 251 log returns; NaN or non-positive prices are
  dropped first. With fewer than 252 valid closes the target is 0 (cash).
* OLS in closed form: b = cov(x, y) / var(x), a = mean(y) - b * mean(x), with
  x = r[:-1] and y = r[1:]. If x has zero variance, b = 0 and a = mean(y).
* The target (1.0 or 0.0) is returned every day; a fully invested position
  stays at 100% between days, so re-sending it does not trade.
* lookback = 260 sessions leaves a small margin above the 252 closes needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ASHR"
N_RETURNS = 251          # 250 regression pairs
N_PRICES = N_RETURNS + 1  # 252 closes
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        close = close[close > 0.0]
        if len(close) < N_PRICES:
            return {TICKER: 0.0}

        p = close.iloc[-N_PRICES:].to_numpy(dtype=float)
        r = np.diff(np.log(p))
        r = r[np.isfinite(r)]
        if len(r) < 2:
            return {TICKER: 0.0}

        x = r[:-1]
        y = r[1:]
        x_mean = float(x.mean())
        y_mean = float(y.mean())
        var_x = float(((x - x_mean) ** 2).sum())
        if var_x <= 0.0:
            b = 0.0
            a = y_mean
        else:
            b = float(((x - x_mean) * (y - y_mean)).sum()) / var_x
            a = y_mean - b * x_mean

        forecast = a + b * float(r[-1])
        if not np.isfinite(forecast):
            return {TICKER: 0.0}
        return {TICKER: LONG_WEIGHT if forecast > 0.0 else 0.0}
