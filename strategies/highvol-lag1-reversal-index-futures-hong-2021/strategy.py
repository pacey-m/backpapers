"""High-volatility lag-1 reversal on US equity index futures.

Paper: Hong, H., Bian, Z. and Lee, C.-C. (2021), "COVID-19 and instability of
stock market performance: evidence from the U.S.", Financial Innovation 7, 12.
doi:10.1186/s40854-021-00229-1

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, YM=F (front-contract back-adjusted futures). Use daily
   close-to-close simple returns r_t of each future. Decide daily on each
   session close.
2. Regime gate per future: compute vol21 = standard deviation of the last 21
   daily returns, and volLong = median of the rolling 21-day standard deviation
   over the previous 250 sessions. The future is in the high-vol regime if
   vol21 > 1.25 * volLong (assume it needs at least 300 sessions of history,
   otherwise flat).
3. Prediction per future: over the last 120 sessions, run an OLS regression of
   r_t on a constant and r_{t-1}, giving alpha and beta. Forecast the next-day
   return as f = alpha + beta * r_today.
4. Signal: if the future is in the high-vol regime and beta < 0, go long when
   f > 0 and short when f < 0. In every other case (calm regime or beta >= 0)
   the signal is 0.
5. Weights: each future gets signal * (1/3). The sum of absolute weights is
   therefore at most 1, which is the gross exposure cap. Futures with signal 0
   get weight 0 and the remaining capital is idle (no interest).
6. Rebalance daily. Orders fill at the next session's close, using the engine's
   standard execution.

Implementation notes
* Simple returns come from the back-adjusted prices (returns are real returns of
  the contract held). Standard deviations use pandas' default sample std (ddof=1).
* "Previous 250 sessions" is read as the 250 rolling 21-day std values ending
  the session before today (today's vol21 is excluded from the median).
* "At least 300 sessions of history" means at least 300 daily returns
  (301 prices); otherwise that future is flat. lookback = 320 covers this.
* OLS in closed form over the last 120 (r_{t-1}, r_t) pairs, the latest pair
  having y = r_today: beta = cov(x, y) / var(x), alpha = mean(y) - beta*mean(x).
  If var(x) is 0, or f is exactly 0, the signal is 0.
* A full weight vector is returned every day (no "keep" values).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 21
LONG_WINDOW = 250
VOL_MULT = 1.25
MIN_RETURNS = 300
REG_WINDOW = 120
WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "YM=F"]
    rebalance = "D"
    lookback = 320

    def _signal(self, px: pd.Series) -> float:
        r = px.dropna().pct_change().dropna()
        if len(r) < MIN_RETURNS:
            return 0.0

        roll_std = r.rolling(VOL_WINDOW).std()
        vol21 = float(roll_std.iloc[-1])
        vol_long = float(roll_std.iloc[-LONG_WINDOW - 1:-1].median())
        if not (np.isfinite(vol21) and np.isfinite(vol_long)):
            return 0.0
        if not vol21 > VOL_MULT * vol_long:
            return 0.0

        vals = r.to_numpy(dtype=float)
        x = vals[-REG_WINDOW - 1:-1]
        y = vals[-REG_WINDOW:]
        x_mean, y_mean = x.mean(), y.mean()
        var_x = float(((x - x_mean) ** 2).mean())
        if var_x <= 0.0:
            return 0.0
        beta = float(((x - x_mean) * (y - y_mean)).mean()) / var_x
        alpha = float(y_mean) - beta * float(x_mean)
        if not beta < 0.0:
            return 0.0

        f = alpha + beta * float(vals[-1])
        if not np.isfinite(f):
            return 0.0
        if f > 0.0:
            return 1.0
        if f < 0.0:
            return -1.0
        return 0.0

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: float(self._signal(prices[t]) * WEIGHT) for t in self.universe}
