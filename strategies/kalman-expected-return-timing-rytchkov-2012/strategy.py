"""Kalman-filtered expected return timing on SPY.

Paper: Rytchkov, O. (2012), "Filtering Out Expected Dividends and Expected
Returns", Quarterly Journal of Finance. doi:10.1142/s2010139212500127

Rules (meta.json "rules"):
1. At each month-end, take SPY month-end adjusted closes from the available
   history (about 30 months at most, because only about 700 sessions are
   visible) and compute monthly log returns r_t.
2. State-space model: r_t = mu_{t-1} + e_t with e_t ~ N(0, 0.045^2);
   mu_t = (1-0.95)*m + 0.95*mu_{t-1} + u_t with u_t ~ N(0, 0.006^2), where m is
   the sample mean of r_t in the window.
3. Run the standard Kalman filter forward through the window. Initialise mu at
   m and its variance at the stationary variance 0.006^2/(1-0.95^2).
4. Take the filtered expected return for next month:
   mu_hat = (1-0.95)*m + 0.95*(the last filtered mu).
5. If mu_hat > m, hold 100% SPY; otherwise hold 0% (cash, no interest).
6. Require at least 18 monthly returns in the window before trading; otherwise
   stay in cash.
7. Expected to be out of the market roughly 40-50% of the time (descriptive;
   no code).

Implementation notes
* Month-end closes are the last close of each calendar month in the window;
  the decision date's close is the latest one. (The engine's forced first
  decision is not a month-end; there the latest close stands in for it.)
* The filter runs on the demeaned state x = mu - m, so x_t = 0.95*x_{t-1} + u_t
  and the observation is r_t - m = x_{t-1} + e_t (H = 1).
* Prior on mu_0: x = 0 with the stationary variance. For each r_t: update the
  prior on x_{t-1} with r_t (Kalman gain K = P / (P + 0.045^2)), giving the
  filtered mu_{t-1}; then predict x_t = 0.95*x, P = 0.95^2*P + 0.006^2 as the
  prior for the next step. After the last return, mu_hat = m + 0.95*x_filtered,
  so mu_hat > m exactly when the last filtered x is positive.
* lookback = 700 sessions (about 33 month-ends).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PHI = 0.95
OBS_SD = 0.045
STATE_SD = 0.006
MIN_RETURNS = 18


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices["SPY"].dropna()
        month_end = closes.groupby(closes.index.to_period("M")).last()
        rets = np.log(month_end).diff().dropna().to_numpy(dtype=float)
        if len(rets) < MIN_RETURNS or not np.all(np.isfinite(rets)):
            return {"SPY": 0.0}

        m = float(rets.mean())
        obs_var = OBS_SD ** 2
        state_var = STATE_SD ** 2
        x = 0.0
        p = state_var / (1.0 - PHI ** 2)
        x_filt = x
        for i, r in enumerate(rets):
            gain = p / (p + obs_var)
            x_filt = x + gain * (r - m - x)
            p_filt = (1.0 - gain) * p
            x = PHI * x_filt
            p = PHI ** 2 * p_filt + state_var

        mu_hat = (1.0 - PHI) * m + PHI * (m + x_filt)
        return {"SPY": 1.0 if mu_hat > m else 0.0}
