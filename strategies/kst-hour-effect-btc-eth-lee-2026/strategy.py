"""Upbit 8am-rise / 9am-fall hour-of-day effect on BTC and ETH.

Paper: Lee, M. (2026), "업비트 원화마켓 가상자산의 시간대 효과: 오전 8시 상승과
9시 하락, 그리고 '새벽 급등 후 9시 붕괴' 가설의 검증 (보완판)", Zenodo.
doi:10.5281/zenodo.25547291

Rules (meta.json "rules"):
1. Universe: BTC-USD and ETH-USD (Coinbase 1-minute data, decision times in
   UTC). Use 60-minute bars, or whatever bar size the engine needs. The rule
   uses only the clock time.
2. Decision at 23:00 UTC (= 08:00 KST): set weights +0.5 BTC-USD and +0.5
   ETH-USD (long, gross 1.0). The order fills one minute later.
3. Decision at 'close' (24:00 UTC = 09:00 KST): set weights -0.5 BTC-USD and
   -0.5 ETH-USD (short, gross 1.0).
4. Decision at 02:00 UTC (= 11:00 KST): set all weights to 0 (flat).
5. Stay flat from 02:00 UTC until 23:00 UTC. Repeat every UTC day, weekends
   included.
6. Expected to be invested about 3 hours out of 24, so flat about 87% of the
   time. There are no stops or other filters.

Implementation notes
* decision_times = ["23:00", "close", "02:00"] (UTC). The "close" decision is
  recognised by ctx.is_close; the others by the hour of ctx.time.
* At "close" the portfolio goes straight from +0.5/+0.5 to -0.5/-0.5.
* Any other decision (e.g. a forced initial decision at an unexpected time)
  returns flat weights. If either coin has no finite latest bar, the strategy
  also goes flat (a safety reading of "if data is missing"; the rules
  themselves use only the clock).
* Prices are not used for the signal; 60-minute bars with lookback 2 are
  requested only to check that data exists.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["BTC-USD", "ETH-USD"]
LEG = 0.5
LONG_HOUR = 23
FLAT_HOUR = 2


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "I"
    decision_times = ["23:00", "close", "02:00"]
    bar = "60Min"
    fields = ["close"]
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in TICKERS}
        if len(prices) == 0 or any(t not in prices.columns for t in TICKERS):
            return flat
        last = prices.iloc[-1]
        if any(not math.isfinite(float(last[t])) for t in TICKERS):
            return flat

        if ctx.is_close:
            return {t: -LEG for t in TICKERS}
        if ctx.time is None:
            return flat
        if ctx.time.hour == LONG_HOUR and ctx.time.minute == 0:
            return {t: LEG for t in TICKERS}
        return flat
