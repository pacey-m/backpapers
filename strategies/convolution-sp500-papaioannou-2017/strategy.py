"""S&P 500 futures timing from cross-asset return signals.

Paper: Papaioannou, P., Dionysopoulos, T., Janetzko, D. and Siettos, C. (2017),
"S&P500 Forecasting and Trading using Convolution Analysis of Major Asset
Classes". arXiv:1612.04370

Rules (meta.json "rules"):
1. Trade only the E-mini S&P 500 future (ES=F). All other instruments are
   signal-only and always have weight 0. Decide every session (D).
2. Forecasting series (21), each as a daily log return: ES=F, NQ=F, ZT=F, ZF=F,
   ZN=F, NG=F, GC=F, SI=F, CL=F, ZC=F; EURUSD = r(6E); USDJPY = -r(6J);
   EURJPY = r(6E) - r(6J); EURCHF = r(6E) - r(6S); GBPUSD = r(6B);
   EURGBP = r(6E) - r(6B); AUDUSD = r(6A); AUDJPY = r(6A) - r(6J);
   NZDUSD = r(6N); EURAUD = r(6E) - r(6A); USDMXN = -r(6M), where r(X) is the
   daily log return of future X.
3. For each series i, take the exponential moving average of its daily log
   returns with a lag of 3 sessions (span 3, smoothing factor 0.5, recursive
   form). The signal s_i(t) is the sign of that average: +1, -1 or 0.
4. For each series, build the daily track record x_i(t) = s_i(t-1) * r_ES(t),
   without costs.
5. On date t, compute for each series the annualised Sharpe ratio of x_i over
   all history up to and including t, requiring at least 252 observations. The
   orientation o_i is +1 if the Sharpe ratio is positive and -1 if negative.
6. The combined signal c(t) is the equal-weighted average of o_i * s_i(t) over
   all series that have an orientation on date t.
7. Form the unscaled strategy returns y(u) = c(u-1) * r_ES(u), where each
   c(u-1) uses only the orientations known on date u-1. Take the standard
   deviation of y over the last 60 sessions up to t, times sqrt(252). The ES=F
   weight is c(t) * 0.01 / that volatility, clipped to -2..+2. The weight is 0
   if the volatility is zero or not yet available.

Implementation notes
* All history so far is used (expanding = True). lookback = 314 rows is the
  least that gives 252 track record observations and then 60 values of y.
* The Sharpe ratio's sign is the sign of the mean of x_i where its standard
  deviation is positive (an exactly zero mean gives orientation 0).
* A non-positive or missing price makes the return missing. That series' signal
  is then 0 on that day, and the observation is left out of its track record. It
  still counts in the average of rule 6 if it has an orientation.
* The EMA is pandas ewm(span=3, adjust=False).
* All 60 values of y are required; otherwise the weight is 0.
* Orders fill at the next session's close (engine convention).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "ES=F"
EMA_SPAN = 3
MIN_OBS = 252
VOL_WINDOW = 60
TARGET_VOL = 0.01
MAX_WEIGHT = 2.0
ANNUAL = 252

# Forecasting series: name -> ((future, coefficient on its log return), ...)
SERIES: dict[str, tuple[tuple[str, float], ...]] = {
    "ES": (("ES=F", 1.0),),
    "NQ": (("NQ=F", 1.0),),
    "ZT": (("ZT=F", 1.0),),
    "ZF": (("ZF=F", 1.0),),
    "ZN": (("ZN=F", 1.0),),
    "NG": (("NG=F", 1.0),),
    "GC": (("GC=F", 1.0),),
    "SI": (("SI=F", 1.0),),
    "CL": (("CL=F", 1.0),),
    "ZC": (("ZC=F", 1.0),),
    "EURUSD": (("6E=F", 1.0),),
    "USDJPY": (("6J=F", -1.0),),
    "EURJPY": (("6E=F", 1.0), ("6J=F", -1.0)),
    "EURCHF": (("6E=F", 1.0), ("6S=F", -1.0)),
    "GBPUSD": (("6B=F", 1.0),),
    "EURGBP": (("6E=F", 1.0), ("6B=F", -1.0)),
    "AUDUSD": (("6A=F", 1.0),),
    "AUDJPY": (("6A=F", 1.0), ("6J=F", -1.0)),
    "NZDUSD": (("6N=F", 1.0),),
    "EURAUD": (("6E=F", 1.0), ("6A=F", -1.0)),
    "USDMXN": (("6M=F", -1.0),),
}


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZT=F", "ZF=F", "ZN=F", "CL=F", "NG=F", "GC=F", "SI=F",
        "ZC=F", "6E=F", "6J=F", "6B=F", "6A=F", "6N=F", "6M=F", "6S=F",
    ]
    rebalance = "D"
    lookback = 314
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = np.log(prices.where(prices > 0.0)).diff()
        series = pd.DataFrame(
            {name: sum(coef * returns[ticker] for ticker, coef in legs) for name, legs in SERIES.items()}
        )
        es_returns = returns[TRADED]

        # Signal: sign of the EMA; NaN where the series' return is missing.
        ema = series.ewm(span=EMA_SPAN, adjust=False).mean()
        signal = np.sign(ema).where(series.notna())

        # Orientation from each series' expanding track record on ES.
        track = signal.shift(1).mul(es_returns, axis=0)
        history = track.expanding(min_periods=MIN_OBS)
        orientation = np.sign(history.mean()).where(history.std() > 0.0)

        # Average over the series with an orientation (NaN if there is none).
        combined = (orientation * signal.fillna(0.0)).mean(axis=1)

        recent = (combined.shift(1) * es_returns).iloc[-VOL_WINDOW:]
        if len(recent) < VOL_WINDOW or bool(recent.isna().any()):
            return {TRADED: 0.0}
        vol = float(recent.std()) * math.sqrt(ANNUAL)
        current = float(combined.iloc[-1])
        if not math.isfinite(vol) or vol <= 0.0 or not math.isfinite(current):
            return {TRADED: 0.0}

        weight = current * TARGET_VOL / vol
        return {TRADED: max(-MAX_WEIGHT, min(MAX_WEIGHT, weight))}
