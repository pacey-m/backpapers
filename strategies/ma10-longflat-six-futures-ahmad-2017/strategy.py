"""10-day moving average long/flat on six cross-asset futures.

Paper: Ahmad, M. I., Guohui, W., Rafiq, M. Y., Hasan, M., Chohan, A.-U.-H. and
Sattar, A. (2017), "Assesing Performance of Moving Average Investment Timing
Strategy Over the UK Stock Market", The Journal of Developing Areas.
doi:10.1353/jda.2017.0077

Rules (meta.json "rules"):
1. Universe: ES=F, ZN=F, GC=F, CL=F, 6E=F, ZC=F. Each has a fixed slice of 1/6
   of NAV.
2. Decide each session (daily rebalance). For each future, build a return index
   by cumulating its daily returns from the back-adjusted series
   (index_t = index_{t-1} * (1 + r_t)). Do not use raw price levels.
3. Compute the 10-day simple moving average of the index, using the current
   close and the previous 9 closes.
4. If the index close is above its 10-day moving average, the target weight for
   that future is +1/6. Otherwise the weight is 0 (flat). No shorting.
5. Capital in flat slices stays in cash and earns nothing. Total gross exposure
   is therefore between 0 and 1.
6. Trades execute at the next session's close under the engine's standard
   convention.
7. Expect each market to be flat roughly 40-45% of the time.

Implementation notes
* Daily return r_t = p_t / p_{t-1} - 1. Where the previous back-adjusted price
  is non-positive (or either price is missing) the return is undefined and is
  set to 0, so the index carries forward unchanged.
* The index starts at 1 on the first row of the window; the SMA comparison does
  not depend on the starting level.
* Ambiguity: "fixed slice of 1/6" with a daily decision is read in the simplest
  way: every session the target weights (1/6 or 0) are sent in full, so long
  slices are reset to exactly 1/6 of NAV each session (drift is rebalanced).
* A future with fewer than 10 valid prices in the window, or a missing latest
  price, gets weight 0.
* Strictly "above": index close equal to its SMA means flat.
* lookback = 30 sessions, more than enough for the 10-session average.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = ["ES=F", "ZN=F", "GC=F", "CL=F", "6E=F", "ZC=F"]
SMA_DAYS = 10
SLICE = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            p = prices[t].astype(float)
            if p.notna().sum() < SMA_DAYS or pd.isna(p.iloc[-1]):
                out[t] = 0.0
                continue
            prev = p.shift(1)
            valid = (prev > 0.0) & prev.notna() & p.notna()
            ret = (p / prev.where(valid) - 1.0).where(valid, 0.0)
            ret = ret.replace([np.inf, -np.inf], 0.0).fillna(0.0)
            index = (1.0 + ret).cumprod()
            sma = float(index.iloc[-SMA_DAYS:].mean())
            last = float(index.iloc[-1])
            if np.isfinite(last) and np.isfinite(sma) and last > sma:
                out[t] = SLICE
            else:
                out[t] = 0.0
        return out
