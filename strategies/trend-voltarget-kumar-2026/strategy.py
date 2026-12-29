"""200-day trend filter with a 15% volatility target on SPY.

Paper: Kumar, N. K. P. (2026), "Backtest Validator: a test battery for killing
false positives in trading-signal research", Zenodo. doi:10.5281/zenodo.25536055

Rules (meta.json "rules"):
1. Trade only SPY and decide at the close of every session. Trend filter:
   compute the simple average of the last 200 daily closes, including today's
   (daily closes and a simple average are our choice). The trend is up only if
   today's close is strictly above that average.
2. Volatility estimate: the sample standard deviation of the last 20 daily simple
   returns, including today's, multiplied by the square root of 252. The
   20-session window is read from the rule's code name; the estimator and
   annualisation are our choice.
3. If the trend is up, set the SPY weight to 15% divided by the volatility
   estimate, capped at 100% of NAV. The weight is reset to this target every
   session (our choice: no rebalancing band).
4. If the trend is not up, set the SPY weight to 0%. Capital not in SPY stays in
   cash. There is no shorting, leverage or stop. The strategy is expected to be
   fully out of the market roughly a quarter to a third of the time, and only
   partly invested when volatility is above 15%.

Implementation notes
* A target is returned on every decision date (never None).
* With fewer than 200 closes available the weight is 0.
* If the trend is up and the volatility estimate is zero or not finite, the
  weight is 1.0 (the cap).
* Cash earns nothing in the engine.
* lookback = 200 sessions: exactly the trend window, which also covers the 21
  closes needed for 20 returns.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TREND_WINDOW = 200
VOL_WINDOW = 20
TARGET_VOL = 0.15
MAX_WEIGHT = 1.0
ANNUALISATION = 252.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = TREND_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices["SPY"].dropna()
        if len(close) < TREND_WINDOW:
            return {"SPY": 0.0}

        average = float(close.iloc[-TREND_WINDOW:].mean())
        if not float(close.iloc[-1]) > average:
            return {"SPY": 0.0}

        returns = close.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:]
        vol = float(returns.std(ddof=1)) * math.sqrt(ANNUALISATION)
        if not math.isfinite(vol) or vol <= 0.0:
            return {"SPY": MAX_WEIGHT}
        return {"SPY": min(TARGET_VOL / vol, MAX_WEIGHT)}
