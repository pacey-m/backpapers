"""12-month moving average long/short on cross-asset futures.

Paper: Glabadanidis, P. (2015), "Market Timing With Moving Averages",
International Review of Finance. doi:10.1111/irfi.12052

Rules (meta.json "rules"):
1. Universe: ES=F, ZN=F, GC=F, CL=F, 6E=F, ZC=F, each as its own slice.
2. At each month-end, build a back-adjusted price index per future by
   cumulating daily returns; take the last close of each of the last 12
   calendar months (the current month-end and the 11 before it).
3. Compute the simple average of those 12 month-end values (the 12-month MA).
4. Signal is +1 if the current month-end close is above the MA, otherwise -1.
5. Risk sizing: estimate each future's annualised volatility from the last 60
   daily returns (min 40 observations). Raw weight = signal * (10% / vol) / 6
   per market, so each slice targets about 10% volatility divided by six.
6. If the sum of absolute weights exceeds 2, scale all weights down
   proportionally to a sum of 2.
7. Hold until the next month-end; no cash interest is assumed.

Implementation notes
* The price index is the cumulative product of (1 + daily return) computed from
  the back-adjusted settlement prices, so the MA comparison does not depend on
  the scale of the back-adjusted levels.
* Month-end values are the last index value of each calendar month in the
  window; the decision date's value is the latest one (the "current month-end").
  The engine's forced first decision is not a month-end; there the latest
  close stands in for the current month-end.
* If fewer than 12 calendar months are in the window, or returns are not
  finite, that market gets no position. With lookback = 300 sessions
  (about 14 months) this does not happen in practice.
* Volatility is the sample standard deviation (ddof=1) of the available daily
  returns among the last 60, times sqrt(252); with fewer than 40 valid
  returns, or zero volatility, the market gets weight 0.
* Weights are notional futures exposure; no renormalisation unless gross > 2.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MA_MONTHS = 12
VOL_WINDOW = 60
VOL_MIN_OBS = 40
TARGET_VOL = 0.10
N_MARKETS = 6
MAX_GROSS = 2.0
ANNUALISATION = 252.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "GC=F", "CL=F", "6E=F", "ZC=F"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices.pct_change().iloc[1:]
        out: dict[str, float] = {t: 0.0 for t in self.universe}

        for t in self.universe:
            r = returns[t].replace([np.inf, -np.inf], np.nan)
            if r.isna().any() or len(r) == 0:
                continue
            index = (1.0 + r).cumprod()
            month_end = index.groupby(index.index.to_period("M")).last()
            if len(month_end) < MA_MONTHS:
                continue
            ma = float(month_end.iloc[-MA_MONTHS:].mean())
            current = float(index.iloc[-1])
            if not (math.isfinite(ma) and math.isfinite(current)):
                continue
            signal = 1.0 if current > ma else -1.0

            recent = r.iloc[-VOL_WINDOW:].dropna()
            if len(recent) < VOL_MIN_OBS:
                continue
            vol = float(recent.std()) * math.sqrt(ANNUALISATION)
            if not math.isfinite(vol) or vol <= 0.0:
                continue
            out[t] = signal * (TARGET_VOL / vol) / N_MARKETS

        gross = sum(abs(w) for w in out.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            out = {t: w * scale for t, w in out.items()}
        return {t: float(w) for t, w in out.items()}
