"""Conditional volatility targeting on the S&P 500.

Paper: Bongaerts, D., Kang, X. and van Dijk, M. A. (2020), "Conditional
Volatility Targeting", Financial Analysts Journal.
doi:10.1080/0015198x.2020.1790853

Rules (meta.json "rules"):
1. At each month-end session, compute daily SPY simple returns from the
   available history (about 700 sessions).
2. Define realized volatility on each day as the standard deviation of the
   previous 126 daily returns. Build the series of this volatility over all
   days in the window where it is defined.
3. Let v be the latest realized volatility, and let p be its percentile rank
   within that series, including the latest value. Let vmed be the median of
   the series.
4. If p >= 80% (high-volatility extreme): target SPY weight =
   max(0.25, min(1, vmed / v)).
5. If p <= 20% (low-volatility extreme): target SPY weight = min(1.5, vmed / v).
6. Otherwise the target SPY weight is 1.0.
7. The rest of the capital is held in cash (weight 0, no interest). Weights are
   never negative. Trades execute at the next session close.
8. Expected behaviour: fully invested about 60% of the time, reduced about 20%
   of the time, levered at most 1.5x about 20% of the time.

Implementation notes
* "The previous 126 daily returns" on day d is read as the 126 returns ending
  at and including d (a trailing rolling window), so the latest value uses the
  decision date's return. Standard deviation uses pandas' default (ddof=1).
* Percentile rank p = fraction of the volatility series that is <= v
  (as specified in the extraction notes).
* Per the extraction notes, if fewer than 300 volatility observations are
  available (or v is not positive/finite), the weight is 1.0. With
  lookback = 700 there are 699 returns and 574 volatility observations, so
  this fallback should not trigger in practice.
* Execution at the next session close is handled by the engine.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 126
HIGH_PCT = 0.80
LOW_PCT = 0.20
FLOOR = 0.25
CAP = 1.5
MIN_VOL_OBS = 300


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = prices["SPY"].pct_change()
        vol = rets.rolling(VOL_WINDOW).std().dropna()
        if len(vol) < MIN_VOL_OBS:
            return {"SPY": 1.0}

        v = float(vol.iloc[-1])
        if not math.isfinite(v) or v <= 0.0:
            return {"SPY": 1.0}

        p = float((vol <= v).mean())
        vmed = float(vol.median())
        ratio = vmed / v

        if p >= HIGH_PCT:
            w = max(FLOOR, min(1.0, ratio))
        elif p <= LOW_PCT:
            w = min(CAP, ratio)
        else:
            w = 1.0

        if not math.isfinite(w) or w < 0.0:
            w = 1.0
        return {"SPY": float(w)}
