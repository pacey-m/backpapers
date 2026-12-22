"""Rolling autocorrelation sign rule on CEE-region country ETFs.

Paper: Guidi, F., Gupta, R. and Maheshwari, S. (2011), "Weak-form Market
Efficiency and Calendar Anomalies for Eastern Europe Equity Markets",
Journal of Emerging Market Finance 10(3). doi:10.1177/097265271101000304

Rules (meta.json "rules"):
1. Universe: EPOL, TUR, GREK. Each gets a slice of 1/3 of NAV. Rebalance daily
   on the close.
2. For each ETF on each decision date, compute simple daily close-to-close
   returns over the last 250 sessions and the lag-1 autocorrelation rho of that
   return series (the correlation of r_t with r_{t-1}).
3. Signal: if rho > 0.05, the ETF's position is sign(r_today) times its slice
   (continuation). If rho < -0.05, the position is -sign(r_today) times its
   slice (reversal). If |rho| <= 0.05, or r_today is 0, hold no position in
   that ETF (cash).
4. Target weight of each ETF is +1/3, -1/3 or 0 per the signal. Gross exposure
   is therefore at most 1. Cash earns nothing.
5. Trades execute at the next session's close, as in the engine. An ETF without
   250 sessions of history yet is skipped (weight 0).

Implementation notes
* The 250 returns come from the last 251 closes; r_today is the last of them
  (the return into the decision date's close).
* rho is pandas Series.autocorr(lag=1) on those 250 returns. A NaN rho (e.g. a
  constant series) or a NaN return means no position.
* Weights for all three tickers are returned every day, so positions are reset
  to exactly +-1/3 or 0 at each decision (the rules rebalance daily).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
THRESHOLD = 0.05
SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["EPOL", "TUR", "GREK"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            out[t] = 0.0
            if t not in prices.columns:
                continue
            closes = prices[t].dropna()
            if len(closes) < WINDOW + 1:
                continue
            rets = closes.iloc[-(WINDOW + 1):].pct_change().iloc[1:]
            rho = rets.autocorr(lag=1)
            r_today = float(rets.iloc[-1])
            if rho is None or not math.isfinite(rho) or not math.isfinite(r_today):
                continue
            if r_today == 0.0:
                continue
            direction = float(np.sign(r_today))
            if rho > THRESHOLD:
                out[t] = direction * SLICE
            elif rho < -THRESHOLD:
                out[t] = -direction * SLICE
        return out
