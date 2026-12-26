"""Crude oil volatility timing with option-implied volatility.

Paper: Gilder, D. and Tsiaras, L. (2020), "Volatility Forecasts Embedded in the
Prices of Crude-Oil Options", Journal of Futures Markets.
doi:10.2139/ssrn.3590281

Rules (meta.json "rules"; d is the decision date):
1. Decide on the last session of each week, using USO adjusted closes and ^OVX
   closes up to and including that day. If ^OVX is missing on a USO session, use
   its most recent earlier close.
2. Define the implied variance on session t as IV2(t) = (OVX(t) / 100)^2, an
   annualised figure.
3. Define the subsequent realised variance of session t as RV(t) = (252 / 21)
   times the sum of the squared daily log returns of USO over sessions t+1 to
   t+21.
4. Take the 504 most recent sessions t whose 21 following sessions have all been
   observed by the decision date (the last such t is 21 sessions before d).
   Compute the bias factor k as the median of RV(t) / IV2(t) over them. If fewer
   than 252 such sessions are available, hold no position.
5. Forecast annualised volatility as sigma = sqrt(k * IV2(d)).
6. Set the USO weight to 0.20 / sigma (a 20% annual volatility target), capped
   at 1.5. The weight is never negative.
7. Any capital not in USO stays in cash. A weight above 1 is financed by
   borrowing. ^OVX always has weight 0.
8. The position is always long crude oil; only its size changes, so it is
   essentially never out of the market.

Implementation notes
* Sessions with a missing ratio (no OVX yet, a missing forward return or a
  non-positive IV2) are dropped before the last 504 valid ones are taken.
* If sigma is not finite or not positive, no position is held.
* lookback = 560 sessions covers the 504 + 21 rows needed, with a small margin.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

OIL = "USO"
VOL_INDEX = "^OVX"
FORWARD_SESSIONS = 21
CALIBRATION_SESSIONS = 504
MIN_CALIBRATION_SESSIONS = 252
ANNUAL_SESSIONS = 252.0
TARGET_VOL = 0.20
MAX_WEIGHT = 1.5


class Strategy(BaseStrategy):
    universe = ["USO", "^OVX"]
    rebalance = "W"
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {OIL: 0.0, VOL_INDEX: 0.0}

        iv2 = (prices[VOL_INDEX].ffill() / 100.0) ** 2
        iv2 = iv2.where(iv2 > 0.0)

        squared = np.log(prices[OIL] / prices[OIL].shift(1)) ** 2
        # RV(t) covers sessions t+1..t+21; it is NaN for the last 21 rows.
        realised = (
            squared.rolling(FORWARD_SESSIONS).sum().shift(-FORWARD_SESSIONS)
            * (ANNUAL_SESSIONS / FORWARD_SESSIONS)
        )

        ratios = (realised / iv2).dropna().iloc[-CALIBRATION_SESSIONS:]
        if len(ratios) < MIN_CALIBRATION_SESSIONS:
            return flat

        variance = float(ratios.median()) * float(iv2.iloc[-1])
        if not math.isfinite(variance) or variance <= 0.0:
            return flat

        weight = min(TARGET_VOL / math.sqrt(variance), MAX_WEIGHT)
        return {OIL: float(weight), VOL_INDEX: 0.0}
