"""High-volatility regime lag-1 reversal on the S&P 500.

Paper: Hong, H., Bian, Z. and Lee, C.-C. (2021), "COVID-19 and instability of
stock market performance: evidence from the U.S.", Financial Innovation 7, 12.
doi:10.1186/s40854-021-00229-1

Rules (meta.json "rules"):
1. Daily rebalance on SPY. Compute daily simple returns r_t from adjusted closes.
2. Regime filter: compute the 20-session standard deviation of r (vol20) and its
   median over the previous 250 sessions (vol_med). The regime is 'high
   volatility' if vol20 > 1.5 * vol_med. Otherwise the target weight is 0 (cash).
3. Forecast: in a high-volatility regime, fit an OLS regression over the last
   120 sessions of r_t on a constant and r_{t-1}. Forecast tomorrow's return as
   a + b * r_today.
4. Position: if the forecast is positive, target weight +1.0; if negative,
   target weight -1.0. Never exceed gross exposure of 1.
5. Exit to 0 as soon as the regime filter turns off. Trades execute at the next
   session's close, per the engine.

Implementation notes
* vol20 is the sample standard deviation (ddof=1) of the last 20 daily returns.
* vol_med is the median of vol20 over the 250 sessions before the decision
  date (today's vol20 excluded), our simplest reading of "the previous 250
  sessions".
* The regression uses the 120 most recent (r_{t-1}, r_t) pairs, i.e. the last
  121 returns. A zero forecast, a degenerate regressor or any NaN gives weight 0.
* Without enough history for every signal, the target weight is 0.
* When the target has the same sign as the current position (or both are flat),
  the strategy returns None so the position is kept rather than rebalanced back
  to exactly +/-1.0 every day; otherwise it trades to the target.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
VOL_WINDOW = 20
MEDIAN_WINDOW = 250
VOL_MULT = 1.5
REG_WINDOW = 120
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 300

    def _target(self, prices: pd.DataFrame) -> float:
        r = prices[TICKER].pct_change().iloc[1:]
        vol20 = r.rolling(VOL_WINDOW).std().dropna()
        if len(vol20) < MEDIAN_WINDOW + 1:
            return 0.0
        vol_now = float(vol20.iloc[-1])
        vol_med = float(vol20.iloc[-MEDIAN_WINDOW - 1:-1].median())
        if not (math.isfinite(vol_now) and math.isfinite(vol_med)):
            return 0.0
        if not vol_now > VOL_MULT * vol_med:
            return 0.0

        rv = r.to_numpy(dtype=float)
        if len(rv) < REG_WINDOW + 1:
            return 0.0
        y = rv[-REG_WINDOW:]
        x = rv[-REG_WINDOW - 1:-1]
        if not (np.all(np.isfinite(x)) and np.all(np.isfinite(y))):
            return 0.0
        x_dev = x - x.mean()
        var_x = float((x_dev ** 2).sum())
        if var_x <= 0.0:
            return 0.0
        b = float((x_dev * (y - y.mean())).sum()) / var_x
        a = float(y.mean()) - b * float(x.mean())
        forecast = a + b * float(rv[-1])
        if not math.isfinite(forecast) or forecast == 0.0:
            return 0.0
        return WEIGHT if forecast > 0.0 else -WEIGHT

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = self._target(prices)
        held = float(ctx.holdings.get(TICKER, 0.0))
        held_sign = (held > 0.0) - (held < 0.0)
        target_sign = (target > 0.0) - (target < 0.0)
        if held_sign == target_sign:
            return None
        return {TICKER: float(target)}
