"""Sparse 600-day moving average long/short on multi-asset futures.

Paper: Chang, C.-L., Ilomäki, J., Laurila, H. and McAleer, M. J. (2018),
"Long Run Returns Predictability and Volatility with Moving Averages",
Risks 6(4), 105. doi:10.3390/risks6040105

Rules (meta.json "rules"):
1. Universe: ES=F, ZN=F, GC=F, CL=F, 6E=F. For each market build a continuous
   price index by compounding the daily returns of the back-adjusted series
   (start index at 1.0 at the beginning of the available window). Use this
   index, not raw price levels, for the signal.
2. Signal on each weekly decision date t (last session of the week): compute
   the sparse moving average X as the simple mean of the index at sessions
   t, t-22, t-44, ..., t-594 (28 observations, spanning about 600 sessions).
3. If the index at t is above X, the market's signal is +1 (long). If it is
   below or equal to X, the signal is -1 (short). If fewer than 595 sessions
   of history are available for any market, that market's weight is 0.
4. Weights: each market gets signal times 0.2 (equal weight of 1/5), so each
   weight is at most 0.4 in absolute value if the code scales up; use
   signal * 0.4 as the target weight, with gross exposure at most 2.0.
5. Rebalance weekly to these target weights; trades execute at the next
   session's close. No cash interest is assumed.
6. Expected to be short a substantial part of the time in each market, so
   returns differ from a long-only equity position.

Implementation notes
* Rule 4 mentions both 0.2 and 0.4; it ends by saying to use signal * 0.4, so
  each market's target weight is +/-0.4 (gross 2.0 with all five markets).
* The index is cumprod(1 + daily return) of each market's price series over
  the window, starting at 1.0 on the market's first priced row in the window.
* The sparse average samples the index at rows -1, -23, ..., -595 relative to
  the decision date (28 points). A market with fewer than 595 priced rows in
  the window gets weight 0 (applied per market).
* lookback = 700 sessions comfortably covers the 595 rows needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

STEP = 22
N_OBS = 28
MIN_ROWS = STEP * (N_OBS - 1) + 1  # 595
WEIGHT = 0.4


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "GC=F", "CL=F", "6E=F"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            px = prices[t].dropna() if t in prices.columns else pd.Series(dtype=float)
            if len(px) < MIN_ROWS:
                out[t] = 0.0
                continue
            rets = px.pct_change(fill_method=None).fillna(0.0)
            index = (1.0 + rets).cumprod()
            positions = [len(index) - 1 - STEP * k for k in range(N_OBS)]
            sparse_ma = float(index.iloc[positions].mean())
            last = float(index.iloc[-1])
            if not (pd.notna(sparse_ma) and pd.notna(last)):
                out[t] = 0.0
                continue
            out[t] = WEIGHT if last > sparse_ma else -WEIGHT
        return out
