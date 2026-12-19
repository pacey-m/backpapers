"""10-day SMA cross long/short on a multi-asset futures basket.

Paper: Chong, T. T.-L., Cheng, S. H.-S. and Wong, E. N.-Y. (2010), "A Comparison
of Stock Market Efficiency of the BRIC Countries", Technology and Investment
1(4), 235-238. doi:10.4236/ti.2010.14029

Rules (meta.json "rules"):
1. Universe: ES=F, ZN=F, GC=F, CL=F, 6E=F, ZC=F. Rebalance daily on each NYSE
   session.
2. For each future, build a price index from the back-adjusted series using
   daily returns (cumulative product of 1+return), so the level is not
   distorted by roll adjustments.
3. Compute the 10-day simple moving average (SMA) of the index, using the
   current close and the nine previous closes.
4. A buy signal occurs when the previous close was at or below the previous SMA
   and today's close is above today's SMA. A sell signal occurs on the opposite
   cross.
5. Hold a long position after a buy signal and a short position after a sell
   signal. Never stay flat after the first signal. The position is reversed
   only at the opposite cross.
6. In practice the position equals sign(close - SMA10) as of the latest cross.
   If the close equals the SMA exactly, keep the previous position. At the
   first decision date, take the sign of close minus SMA10.
7. Weights: each future gets +1/6 of NAV when long and -1/6 when short, so
   gross exposure is 1 and no volatility scaling is applied.
8. Decisions use the close of day t. Trades execute at the next session's
   close (engine convention).
9. The rule is always invested, long or short in every market, so it is never
   expected to be flat.

Implementation notes
* The position is computed statelessly: the sign of (index - SMA10) on the
  latest session in the window where it is non-zero. Sessions where the close
  equals the SMA exactly are skipped, which is "keep the previous position".
  This equals the cross-and-hold rule of rules 4-5.
* If every available difference in the window is exactly zero (practically
  impossible), the current holding's sign is kept; with no holding the market
  gets no position.
* Rule 1 ("rebalance daily") and rule 7 are read as: every session, return the
  full target weights of +/-1/6, so positions are reset to exactly 1/6 of NAV
  each day (drift is traded back), not held with None.
* lookback = 60 sessions: 10 rows suffice for the SMA; the extra rows let the
  walk-back over exact ties find the previous sign.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 10
WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "GC=F", "CL=F", "6E=F", "ZC=F"]
    rebalance = "D"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            px = prices[t].dropna()
            sign = 0.0
            if len(px) >= SMA_DAYS:
                rets = px.pct_change().fillna(0.0)
                index = (1.0 + rets).cumprod()
                sma = index.rolling(SMA_DAYS).mean()
                diff = (index - sma).dropna()
                nonzero = diff[diff != 0.0]
                if len(nonzero) > 0:
                    sign = float(np.sign(nonzero.iloc[-1]))
            if sign == 0.0:
                held = ctx.holdings.get(t, 0.0)
                sign = float(np.sign(held)) if held else 0.0
            out[t] = sign * WEIGHT
        return out
