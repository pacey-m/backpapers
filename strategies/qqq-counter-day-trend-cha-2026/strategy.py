"""QQQ 20-day trend entered after a counter-trend day.

Paper: Cha, T. (2026), "Does Option Gamma Exposure Add Anything to a Trend
Rule? A Daily Test on QQQ, 2018 to 2026", SSRN working paper.
doi:10.2139/ssrn.7715198

Rules (meta.json "rules"):
1. At the close of each session t, compute QQQ's 20-day return
   R20 = close_t / close_{t-20} - 1 and its 1-day return
   R1 = close_t / close_{t-1} - 1, both from adjusted closes.
2. If R20 > 0 and R1 < 0 (uptrend with a down day), set the QQQ weight to
   +1.0 (100% of NAV long).
3. If R20 < 0 and R1 > 0 (downtrend with an up day), set the QQQ weight to
   -1.0 (100% of NAV short).
4. In all other cases (the day moved with the trend, or either return is
   exactly zero), set the QQQ weight to 0 and hold cash, which earns nothing.
5. Recompute the signal every session; each target is held until the next
   decision.

Implementation notes
* The full target weight is returned at every daily decision (no "no change"),
  as rule 5 asks for a fresh target each session.
* With fewer than 21 closes, or a missing/non-positive price, the weight is 0.
* Strict inequalities: a 20-day or 1-day return of exactly zero means cash.
* Trades fill at the next session's close (engine EXEC_LAG), one day later than
  the paper's signal-close-to-next-close holding; see meta deviations.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
TREND_DAYS = 20
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER]
        if len(close) < TREND_DAYS + 1:
            return {TICKER: 0.0}
        c_t = float(close.iloc[-1])
        c_1 = float(close.iloc[-2])
        c_20 = float(close.iloc[-1 - TREND_DAYS])
        values = (c_t, c_1, c_20)
        if any(not math.isfinite(v) or v <= 0.0 for v in values):
            return {TICKER: 0.0}
        r20 = c_t / c_20 - 1.0
        r1 = c_t / c_1 - 1.0
        if r20 > 0.0 and r1 < 0.0:
            return {TICKER: WEIGHT}
        if r20 < 0.0 and r1 > 0.0:
            return {TICKER: -WEIGHT}
        return {TICKER: 0.0}
