"""US volatility shock: long core US, short periphery markets.

Paper: Yang, M.-Y., Wang, Y.-J., Wu, X. and Lei, Y.-R. (2026), "Extreme shocks
and multidimensional risk spillover across global stock markets: a multilayer
network analysis", Applied Economics. doi:10.1080/00036846.2026.2776237

Rules (meta.json "rules"):
1. Each session compute SPY's daily log returns and the 21-session realized
   volatility (standard deviation of daily returns) for every session in the
   trailing 500 sessions of history.
2. Regime is ON if today's 21-session volatility is above the 80th percentile
   of its own values over the previous 500 sessions (today included in the
   window is acceptable). Otherwise the regime is OFF.
3. When the regime is ON, target weights are SPY +0.50, EEM -0.25, EFA -0.25
   (gross 1.0, net 0).
4. When the regime is OFF, all weights are 0 (cash, no interest).
5. Rebalance daily. Trades execute at the next session's close. Expected to be
   in the market about 20% of the time.

Implementation notes
* Volatility is the sample standard deviation (ddof=1) of the last 21 daily
  log returns of SPY; it is not annualised, since only its rank matters.
* The percentile window is the last 500 rolling-volatility values, today's
  included (allowed by rule 2). The threshold is pandas' quantile(0.80) with
  linear interpolation; "above" is a strict inequality.
* 500 volatility values need 520 log returns, i.e. 521 prices; lookback = 530.
  With fewer than 500 volatility values available, the strategy holds cash.
* Rule 5 says rebalance daily, so the target weights are returned on every
  session (positions are reset to the targets each day while the regime is ON).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 21
PCT_WINDOW = 500
PERCENTILE = 0.80
ON_WEIGHTS = {"SPY": 0.50, "EEM": -0.25, "EFA": -0.25}


class Strategy(BaseStrategy):
    universe = ["SPY", "EEM", "EFA"]
    rebalance = "D"
    lookback = 530

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        log_ret = np.log(prices["SPY"]).diff()
        vol = log_ret.rolling(VOL_WINDOW).std().dropna()
        if len(vol) < PCT_WINDOW:
            return flat
        window = vol.iloc[-PCT_WINDOW:]
        today = float(window.iloc[-1])
        threshold = float(window.quantile(PERCENTILE))
        if not (np.isfinite(today) and np.isfinite(threshold)):
            return flat
        if today > threshold:
            return {t: float(w) for t, w in ON_WEIGHTS.items()}
        return flat
