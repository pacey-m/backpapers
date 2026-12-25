"""Volatility-conditioned feedback trading on US equity index futures.

Paper: Chau, F., Dosmukhambetova, G. B. and Kallinterakis, V. (2013),
"International Financial Reporting Standards and noise trading: Evidence from
central and eastern European countries", Journal of Applied Accounting
Research. doi:10.1108/09675421311282531
(The paper gives no trading rule; these rules are our own translation of its
feedback-trading idea. See meta.json "replication".)

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, YM=F, each with a target gross weight of one third
   (1/3) of NAV.
2. Decide daily at the close. For each future compute r1 = the latest daily
   return, using back-adjusted returns.
3. Compute vol20 = standard deviation of the last 20 daily returns. Compute
   medvol = the median of vol20 over the last 250 sessions (rolling vol20
   values, including today's).
4. If vol20 <= medvol: position = sign(r1) * 1/3 (continue the prior day's
   direction). Otherwise position = -sign(r1) * 1/3 (fade it).
5. If r1 is exactly 0, the weight is 0. Weights are re-set every day, so the
   portfolio is fully invested long or short, with gross exposure of 1.0.
6. Need at least 270 sessions of history before the first signal.

Implementation notes
* Daily returns are close-to-close returns of the back-adjusted settlement
  series (p_t / p_{t-1} - 1), which are real returns of the contract held.
* vol20 is the sample standard deviation (ddof=1, the pandas default) of a
  rolling 20-return window. 250 vol20 values need 269 returns, i.e. 270
  prices; lookback = 300 leaves a margin.
* A future with fewer than 270 priced sessions, or with any missing value in
  the inputs, gets weight 0 (rule 6).
* Weights are returned in full every session, as rule 5 says they are re-set
  daily.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 20
MEDIAN_WINDOW = 250
MIN_HISTORY = 270
SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "YM=F"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = prices / prices.shift(1) - 1.0
        vol20 = rets.rolling(VOL_WINDOW).std()
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns or prices[t].notna().sum() < MIN_HISTORY:
                out[t] = 0.0
                continue
            r1 = float(rets[t].iloc[-1])
            vols = vol20[t].iloc[-MEDIAN_WINDOW:]
            if math.isnan(r1) or vols.isna().any() or len(vols) < MEDIAN_WINDOW:
                out[t] = 0.0
                continue
            if r1 == 0.0:
                out[t] = 0.0
                continue
            v_now = float(vols.iloc[-1])
            med = float(vols.median())
            direction = 1.0 if r1 > 0.0 else -1.0
            if v_now <= med:
                out[t] = direction * SLICE
            else:
                out[t] = -direction * SLICE
        return out
