"""Sentiment-gated technical trend rule on the S&P 500.

Paper: Smith, D. M., Wang, N., Wang, Y. and Zychowicz, E. J. (2016),
"Sentiment and the Effectiveness of Technical Analysis: Evidence from the
Hedge Fund Industry", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109016000843

Rules (meta.json "rules"):
1. Sentiment proxy: on each session, compute the median of the ^VIX close over
   the last 250 sessions. Sentiment is HIGH if today's VIX close is below that
   median, otherwise LOW.
2. Trend signal: compute the 100-session simple moving average of the SPY
   adjusted close, including today's close.
3. If sentiment is HIGH and the SPY close is above its 100-day SMA, target
   weight is +1.0 in SPY.
4. If sentiment is HIGH and the SPY close is below its 100-day SMA, target
   weight is -1.0 in SPY.
5. If sentiment is LOW, target weight is 0 (all cash, earning nothing).
6. The weight on ^VIX is always 0. Decisions are made daily on closes and
   executed at the next session's close.
7. Expected to be flat about half of the time (LOW-sentiment days); the rest is
   long or short.

Implementation notes
* The 250-session VIX window and the 100-session SPY window both end at and
  include the decision date's close.
* If either window lacks enough valid closes, the target is all cash.
* Ambiguity: when the SPY close exactly equals its SMA (neither above nor
  below), the simplest reading is no position, so the target is 0.
* When the target's direction (long, short or flat) already matches the SPY
  position held, the strategy returns None ("no change") so the position is
  kept and drifts with its price instead of being re-traded to exactly
  +/-1.0 every session. A change of direction trades to the full target.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VIX_WINDOW = 250
SMA_WINDOW = 100
TARGET = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "D"
    lookback = 260

    def _target(self, prices: pd.DataFrame) -> float:
        vix = prices["^VIX"].dropna().iloc[-VIX_WINDOW:]
        spy = prices["SPY"].dropna().iloc[-SMA_WINDOW:]
        if len(vix) < VIX_WINDOW or len(spy) < SMA_WINDOW:
            return 0.0
        vix_now = float(prices["^VIX"].iloc[-1])
        spy_now = float(prices["SPY"].iloc[-1])
        if math.isnan(vix_now) or math.isnan(spy_now):
            return 0.0
        if not vix_now < float(vix.median()):
            return 0.0  # LOW sentiment: cash
        sma = float(spy.mean())
        if spy_now > sma:
            return TARGET
        if spy_now < sma:
            return -TARGET
        return 0.0

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = self._target(prices)
        held = float(ctx.holdings.get("SPY", 0.0))
        held_sign = (held > 0.0) - (held < 0.0)
        target_sign = (target > 0.0) - (target < 0.0)
        if held_sign == target_sign and "^VIX" not in ctx.holdings:
            return None
        return {"SPY": float(target), "^VIX": 0.0}
