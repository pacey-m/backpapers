"""Five-Minute Opening Range on the Nasdaq-100.

Source: Carlo Zarattini, Andrew Aziz (2023), "Can Day Trading Really Be Profitable? Evidence of
Sustainable Long-term Profits from Opening Range Breakout (ORB) Day Trading Strategy vs.
Benchmark in the US Stock Market".

Rules (meta.json "rules"):
1. After the first five minutes, go long QQQ if they closed up and short if they closed down. No
   trade if unchanged.
2. The stop is the low (long) or high (short) of those five minutes. The size risks 1% of
   capital between that close and the stop, up to 200% exposure.
3. Check every five minutes. Leave one minute after a bar touches the stop or a gain of ten
   times the risk.
4. Leave at the close in any case. One trade a day.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RISK, TARGET, MAX_GROSS = 0.01, 10.0, 2.0
TIMES = ["%02d:%02d" % (m // 60, m % 60) for m in range(575, 960, 5)]


class Strategy(BaseStrategy):
    universe = ['QQQ']
    rebalance = "I"
    decision_times = TIMES + ["close-1"]
    bar = "5Min"
    fields = ["open", "high", "low", "close"]
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        first = ctx.time.strftime("%H:%M") == "09:35"
        if not first and "QQQ" not in ctx.holdings:
            return None
        today = prices[prices.index >= ctx.time.normalize()]
        o, h, l, c = (today[f]["QQQ"] for f in ("open", "high", "low", "close"))
        if first:
            way = float(np.sign(c.iloc[0] - o.iloc[0]))
            stop = abs(c.iloc[0] - (l.iloc[0] if way > 0 else h.iloc[0])) / c.iloc[0]
            if not way or stop <= 0:
                return {"QQQ": 0.0}
            return {"QQQ": way * min(MAX_GROSS * 0.999, RISK / stop)}
        if ctx.time.minute % 5:                         # the last decision, one minute before the close
            return {"QQQ": 0.0}
        way = float(np.sign(ctx.holdings["QQQ"]))
        entry = ctx.entry_price["QQQ"]
        level = l.iloc[0] if way > 0 else h.iloc[0]
        goal = entry + TARGET * (entry - level)
        hit = (l.iloc[-1] <= level or h.iloc[-1] >= goal) if way > 0 else (h.iloc[-1] >= level or l.iloc[-1] <= goal)
        return {"QQQ": 0.0} if hit else None
