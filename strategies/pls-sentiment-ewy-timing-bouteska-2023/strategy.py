"""PLS price-based sentiment index timing of Korea (EWY).

Paper: Bouteska, A., Sharif, T. and Abedin, M. Z. (2023), "Does investor
sentiment create value for asset pricing? An empirical investigation of the
KOSPI-listed firms", International Journal of Finance & Economics.
doi:10.1002/ijfe.2836

Rules (meta.json "rules"):
1. Decide weekly, on the last session of each week. Use at most the last 700
   sessions of history.
2. Build six daily proxies for EWY at each date t: (1) EWY 21-session return;
   (2) EWY 5-session return; (3) EWY 21-session realized volatility (std of
   daily returns); (4) the ^VIX close; (5) EWY 21-session return minus SPY
   21-session return; (6) EWY close divided by its 252-session maximum, minus 1.
3. Form samples at every 5th session counting back from the decision date (the
   decision date itself is a sample date for the proxies). For each sample date
   s with s+5 inside the history, the target y_s is the EWY simple return from
   s to s+5. Use only samples whose proxies are all available. Require at least
   52 such labelled samples, otherwise hold no position.
4. Standardize each proxy to z-scores using the mean and standard deviation
   over the labelled samples.
5. PLS with one component: the weight of proxy j is w_j = cov(z_j, y) over the
   labelled samples. Normalize w to unit length. The sentiment index is
   S = sum_j w_j * z_j. Apply the same weights and standardization to the
   current date's proxies to get S_now.
6. Regress y on S (OLS with intercept) over the labelled samples. The forecast
   is a + b * S_now.
7. If the forecast is greater than 0, set the EWY weight to +1.0. If it is less
   than or equal to 0, set it to -1.0. SPY and ^VIX always have weight 0. Hold
   until the next weekly decision.
8. Expected exposure is long or short at all times once the 52-sample warm-up
   is done; the strategy is never in cash after warm-up.

Implementation notes
* Sample dates are row positions n-1, n-6, n-11, ... of the window (n rows).
  A sample s is labelled when s+5 <= n-1, so the decision date itself is only
  used for S_now.
* All standard deviations and covariances (realized volatility, z-scores,
  PLS weights, OLS) use ddof=0, applied consistently.
* The 252-session maximum includes the current close. Rolling windows require
  full history (no partial windows), so the current proxies need 253 rows.
* "Hold no position" (too few samples, current proxies missing, or a zero
  standard deviation of a proxy, of the PLS weights or of S) means EWY weight 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK = 700
STEP = 5
RET_LONG = 21
RET_SHORT = 5
VOL_WINDOW = 21
MAX_WINDOW = 252
MIN_SAMPLES = 52


class Strategy(BaseStrategy):
    universe = ["EWY", "SPY", "^VIX"]
    rebalance = "W"
    lookback = LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"EWY": 0.0, "SPY": 0.0, "^VIX": 0.0}
        ewy = prices["EWY"]
        spy = prices["SPY"]
        vix = prices["^VIX"]

        ewy_ret21 = ewy / ewy.shift(RET_LONG) - 1.0
        proxies = pd.DataFrame(
            {
                "ret21": ewy_ret21,
                "ret5": ewy / ewy.shift(RET_SHORT) - 1.0,
                "vol21": ewy.pct_change().rolling(VOL_WINDOW, min_periods=VOL_WINDOW).std(ddof=0),
                "vix": vix,
                "rel21": ewy_ret21 - (spy / spy.shift(RET_LONG) - 1.0),
                "dd252": ewy / ewy.rolling(MAX_WINDOW, min_periods=MAX_WINDOW).max() - 1.0,
            }
        )
        x_all = proxies.to_numpy(dtype=float)
        close = ewy.to_numpy(dtype=float)
        n = len(prices)

        x_now = x_all[n - 1]
        if not np.all(np.isfinite(x_now)):
            return flat

        sample_idx = np.arange(n - 1 - STEP, -1, -STEP)  # labelled: s + 5 <= n - 1
        if len(sample_idx) == 0:
            return flat
        x = x_all[sample_idx]
        y = close[sample_idx + STEP] / close[sample_idx] - 1.0
        ok = np.all(np.isfinite(x), axis=1) & np.isfinite(y)
        x, y = x[ok], y[ok]
        if len(y) < MIN_SAMPLES:
            return flat

        mu = x.mean(axis=0)
        sd = x.std(axis=0, ddof=0)
        if np.any(sd <= 0.0):
            return flat
        z = (x - mu) / sd
        z_now = (x_now - mu) / sd

        y_c = y - y.mean()
        w = (z * y_c[:, None]).mean(axis=0)  # cov(z_j, y), ddof=0
        norm = float(np.sqrt((w ** 2).sum()))
        if norm <= 0.0:
            return flat
        w = w / norm

        s = z @ w
        s_now = float(z_now @ w)
        s_c = s - s.mean()
        var_s = float((s_c ** 2).mean())
        if var_s <= 0.0:
            return flat
        b = float((s_c * y_c).mean()) / var_s
        a = float(y.mean()) - b * float(s.mean())
        forecast = a + b * s_now
        if not np.isfinite(forecast):
            return flat

        return {"EWY": 1.0 if forecast > 0.0 else -1.0, "SPY": 0.0, "^VIX": 0.0}
