"""VIX forecast (HAR) timing of the S&P 500.

Paper: Dudek, G., Pietrzyk, R., Pelka, P., Kasprzyk, M. and Fiszeder, P. (2026),
"Forecasting the VIX index: a comprehensive benchmark of statistical and machine
learning paradigms with feature attribution diagnostics", Information Sciences.
doi:10.1016/j.ins.2026.124540

Rules (meta.json "rules"):
1. Decision daily at the close, using the VIX close and the SPY close of that
   session.
2. Let x_t = ln(VIX_t). Build the features x_t, the mean of x over the last 5
   sessions, and the mean of x over the last 22 sessions.
3. Every day, fit an OLS regression on the most recent 500 sessions of available
   history (about 478 usable observations):
   x_{s+1} = a + b1*x_s + b2*mean5_s + b3*mean22_s. Use only pairs fully known by
   the decision date.
4. Forecast x_{t+1} with the latest features and compute the predicted log
   change d = forecast - x_t.
5. If d < 0 (the VIX is forecast to fall or stay flat), the target weight in SPY
   is 1.0; otherwise the target weight is 0 (cash, earning nothing).
6. The weight on ^VIX is always 0. Expected to be out of the market roughly
   35-50% of the time.
7. If fewer than 300 observations are available, hold SPY at 1.0.

Implementation notes
* lookback = 500 sessions. Rows where SPY or ^VIX is missing (or the VIX is not
  positive) are dropped so both series are aligned on common dates. Features at
  s use only rolling windows ending at s; the target x_{s+1} is the next row, so
  the last usable pair has s = t-1 and every pair is known at t. With 500 rows
  this gives 478 observations (s from row 22 to row 499 as targets).
* OLS is solved with numpy lstsq (intercept plus three features).
* Rule 5 states the test as the strict inequality d < 0; we follow that literal
  test (d == 0 exactly, which practically never happens, means cash).
* If the forecast cannot be computed (non-finite), SPY is held at 1.0, the same
  default as rule 7.
* SPY's weight is returned every day; since it is the only asset, a held 100%
  position stays at 100% and re-sending 1.0 does not trade.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WINDOW = 5
LONG_WINDOW = 22
MIN_OBS = 300
FIT_SESSIONS = 500


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "D"
    lookback = FIT_SESSIONS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        data = prices[["SPY", "^VIX"]].dropna()
        data = data[data["^VIX"] > 0.0].iloc[-FIT_SESSIONS:]
        x = np.log(data["^VIX"].astype(float))
        feats = pd.DataFrame({
            "x": x,
            "m5": x.rolling(SHORT_WINDOW).mean(),
            "m22": x.rolling(LONG_WINDOW).mean(),
        })
        target = x.shift(-1)

        train = feats.assign(y=target).dropna()
        if len(train) < MIN_OBS:
            return {"SPY": 1.0, "^VIX": 0.0}

        X = np.column_stack([np.ones(len(train)), train[["x", "m5", "m22"]].to_numpy()])
        y = train["y"].to_numpy()
        coef, _, _, _ = np.linalg.lstsq(X, y, rcond=None)

        latest = feats.iloc[-1]
        if latest.isna().any():
            return {"SPY": 1.0, "^VIX": 0.0}
        forecast = float(coef[0] + coef[1] * latest["x"] + coef[2] * latest["m5"]
                         + coef[3] * latest["m22"])
        d = forecast - float(latest["x"])
        if not np.isfinite(d):
            return {"SPY": 1.0, "^VIX": 0.0}
        return {"SPY": 1.0 if d < 0.0 else 0.0, "^VIX": 0.0}
