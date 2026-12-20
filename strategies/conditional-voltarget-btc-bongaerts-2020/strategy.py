"""Conditional volatility targeting on Bitcoin.

Paper: Bongaerts, D., Kang, X. and van Dijk, M. A. (2020), "Conditional
Volatility Targeting", Financial Analysts Journal.
doi:10.1080/0015198x.2020.1790853

Rules (meta.json "rules"):
1. Each day, at the close, compute the daily close-to-close simple returns of
   BTC-USD.
2. Realized volatility v_t is the standard deviation of the last 126 daily
   returns, annualized by multiplying by sqrt(365).
3. Build the reference distribution from the series of v values over all
   available days in the window (up to about 574 values, so about 700 days of
   prices). Require at least 250 v values before trading. Before that, hold
   weight 0.
4. Compute q20 and q80 as the 20th and 80th percentiles of that v history
   (including today), and m as its median.
5. High-volatility state (v_t >= q80): target weight = min(1, m / v_t). This
   scales exposure down.
6. Low-volatility state (v_t <= q20): target weight = min(1.5, m / v_t). This
   scales exposure up, with a cap of 1.5.
7. Otherwise (middle 60% of states): target weight = 1.0.
8. The weight is never negative (long-only) and never above 1.5. The remainder
   of the capital is held in cash earning nothing.
9. Rebalance daily. Trades execute at the next session's close.

Implementation notes
* Crypto calendar: one row per UTC day; lookback = 700 days gives 699 returns
  and 574 rolling 126-day volatility values.
* The standard deviation is the sample standard deviation (ddof=1, the pandas
  default); the choice of ddof is not specified in the rules.
* Percentiles and the median use numpy's default linear interpolation.
* If v_t is zero (no price movement over 126 days), m / v_t is treated as
  infinite, so the weight takes its cap for the state.
* The weight is returned every day, as rule 9 says; in the middle state the
  weight of 1.0 matches a fully invested position, so drift creates no trade.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
VOL_WINDOW = 126
ANNUALIZATION = 365.0
MIN_VOL_VALUES = 250
LOW_Q = 0.20
HIGH_Q = 0.80
HIGH_CAP = 1.0
LOW_CAP = 1.5
MID_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        returns = close.pct_change().dropna()
        vol = (returns.rolling(VOL_WINDOW).std() * math.sqrt(ANNUALIZATION)).dropna()
        if len(vol) < MIN_VOL_VALUES:
            return {TICKER: 0.0}

        values = vol.to_numpy(dtype=float)
        v_t = float(values[-1])
        q20 = float(np.quantile(values, LOW_Q))
        q80 = float(np.quantile(values, HIGH_Q))
        m = float(np.median(values))
        ratio = m / v_t if v_t > 0.0 else math.inf

        if v_t >= q80:
            w = min(HIGH_CAP, ratio)
        elif v_t <= q20:
            w = min(LOW_CAP, ratio)
        else:
            w = MID_WEIGHT

        w = max(0.0, min(LOW_CAP, w))
        if not math.isfinite(w):
            w = 0.0
        return {TICKER: float(w)}
