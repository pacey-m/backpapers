"""Risk-neutral skewness timing conditional on pessimism (SKEW proxy).

Paper: Chen, C.-H. (2021), "Investor sentiment, misreaction, and the
skewness-return relationship", Journal of Futures Markets.
doi:10.1002/fut.22215

Rules (meta.json "rules"):
1. Decide on the last session of each week. Target weights are applied via the
   engine's next-close execution.
2. Skew signal: compute the z-score of the latest ^SKEW close against its
   trailing 250-session mean and standard deviation. Higher SKEW means more
   negative risk-neutral skewness. Skew is 'extreme' when z > 0.5.
3. Pessimism proxy: SPY's return over the last 21 sessions is below -2%. This
   stands in for the paper's adjusted put-call implied-volatility spread, which
   is not available.
4. If the skew is extreme AND the pessimism proxy is true, set SPY weight to
   1.0. Otherwise set SPY weight to 0 and hold cash, which earns nothing.
5. ^SKEW always has weight 0. No shorting and no leverage.
6. The strategy is expected to be out of the market well over half the time,
   since both conditions must hold at once.
7. If fewer than 250 sessions of ^SKEW history are available, hold cash.

Implementation notes
* The z-score window is the 250 most recent ^SKEW closes, the decision day
  included; the mean and the sample standard deviation (ddof=1) come from that
  same window. A zero or undefined standard deviation means no signal (cash).
* Missing ^SKEW closes are forward-filled for at most 3 sessions. Days still
  missing after that are dropped before the window is taken. If fewer than 250
  valid closes remain, the strategy holds cash.
* The 21-session SPY return is close[t] / close[t-21] - 1, using adjusted
  closes, so it needs 22 rows.
* The weights are sent every week (SPY in {0, 1}, ^SKEW 0), so a held
  position is reset to 100% at each weekly decision.
* lookback = 300 sessions, which covers the 250-session window with room for
  dropped days.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SKEW = "^SKEW"
SPY = "SPY"
Z_WINDOW = 250
Z_THRESHOLD = 0.5
RET_WINDOW = 21
RET_THRESHOLD = -0.02
MAX_FFILL = 3


class Strategy(BaseStrategy):
    universe = ["SPY", "^SKEW"]
    rebalance = "W"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {SPY: 0.0, SKEW: 0.0}

        skew = prices[SKEW].ffill(limit=MAX_FFILL).dropna()
        if len(skew) < Z_WINDOW:
            return cash
        window = skew.iloc[-Z_WINDOW:]
        std = float(window.std(ddof=1))
        if not math.isfinite(std) or std <= 0.0:
            return cash
        z = (float(window.iloc[-1]) - float(window.mean())) / std

        spy = prices[SPY]
        if len(spy) < RET_WINDOW + 1:
            return cash
        now, then = float(spy.iloc[-1]), float(spy.iloc[-1 - RET_WINDOW])
        if not (math.isfinite(now) and math.isfinite(then)) or then <= 0.0:
            return cash
        ret = now / then - 1.0

        if z > Z_THRESHOLD and ret < RET_THRESHOLD:
            return {SPY: 1.0, SKEW: 0.0}
        return cash
