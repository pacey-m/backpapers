"""Volatility-weighted regression forecast timing of SPY.

Paper: Johnson, T. L. (2018), "A Fresh Look at Return Predictability Using a
More Efficient Estimator", The Review of Asset Pricing Studies.
doi:10.1093/rapstu/ray010

Rules (meta.json "rules"):
1. Instrument: SPY only. Decide on the last session of each week.
2. Predictor: x_t = ln(SPY close_t / mean of SPY closes over the last 252
   sessions including t). Daily return r_t = SPY close_t / SPY close_{t-1} - 1.
3. Volatility estimate: sigma2_t = EWMA of squared daily returns with decay
   0.94, computed with data through t only (seed with the variance of the first
   20 returns).
4. Using the available history (up to about 700 sessions; drop the first 252
   sessions because x is undefined), regress r_{t+1} on x_t for every t whose
   next-day return is known, using weighted least squares with weight
   1/sigma2_t on each observation. This gives intercept a and slope b.
5. Forecast mu = a + b * x_T at the decision date T.
6. If mu > 0, target weight +1.0 in SPY. If mu <= 0, target weight -1.0 in
   SPY. No leverage beyond that, no cash interest.
7. Expected to be short a minority of the time, depending on the sign of the
   fitted forecast.

Implementation notes
* lookback = 700 sessions, the history the rules allow.
* x_t is defined from the 252nd row of the window (a full 252-session mean);
  earlier rows are dropped from the regression.
* EWMA: sigma2 at the 20th return is the population variance (ddof=0) of the
  first 20 returns; afterwards sigma2_t = 0.94 * sigma2_{t-1} + 0.06 * r_t^2.
* Strict alignment: x_t and sigma2_t use data through t, the target is
  r_{t+1}. The last row (target unknown) is used only for the forecast.
* WLS is solved with np.linalg.lstsq after scaling each row by sqrt(1/sigma2_t).
* If fewer than 150 usable observations exist, or the forecast is not finite,
  return None (keep the previous position, i.e. flat if none is held).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MA_WINDOW = 252
EWMA_DECAY = 0.94
SEED_RETURNS = 20
MIN_OBS = 150
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices["SPY"].to_numpy(dtype=float)
        n = len(close)
        if n <= MA_WINDOW:
            return None

        ma = pd.Series(close).rolling(MA_WINDOW).mean().to_numpy()
        x = np.log(close / ma)

        r = np.full(n, np.nan)
        r[1:] = close[1:] / close[:-1] - 1.0

        sigma2 = np.full(n, np.nan)
        sigma2[SEED_RETURNS] = float(np.var(r[1:SEED_RETURNS + 1]))
        for t in range(SEED_RETURNS + 1, n):
            sigma2[t] = EWMA_DECAY * sigma2[t - 1] + (1.0 - EWMA_DECAY) * r[t] ** 2

        xs, ys, ss = x[:-1], r[1:], sigma2[:-1]
        mask = np.isfinite(xs) & np.isfinite(ys) & np.isfinite(ss) & (ss > 0.0)
        if int(mask.sum()) < MIN_OBS:
            return None

        sw = np.sqrt(1.0 / ss[mask])
        design = np.column_stack([np.ones(int(mask.sum())), xs[mask]]) * sw[:, None]
        target = ys[mask] * sw
        coef = np.linalg.lstsq(design, target, rcond=None)[0]

        mu = float(coef[0] + coef[1] * x[-1])
        if not np.isfinite(mu):
            return None
        return {"SPY": WEIGHT if mu > 0.0 else -WEIGHT}
