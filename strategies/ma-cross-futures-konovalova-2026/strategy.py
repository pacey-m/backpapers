"""EMA 12/26 crossover on non-currency futures.

Paper: Коновалова, М.Е., Кузьмина, О.Ю., Лоторева, Н. Н., Кшнякина, М. С. and
Слесаренко, Е.В. (2026), "Evaluating the Effectiveness of Speculative Strategies
Used by Retail Investors in the Forex Market", Economics and Innovation
Management 4(39), 66-75. doi:10.26730/2587-5574-2026-4-66-75

Rules (meta.json "rules"):
1. Trade nine futures (ES=F, ZN=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F).
   This applies the authors' moving-average rule, tested by them on currency
   pairs and gold, to other markets (our choice of markets).
2. Each day, for every future, compute the 12-session and 26-session exponential
   moving averages of daily closes, with smoothing factor 2/(N+1), run
   recursively over all available history in the window and started at its first
   close (our choice of smoothing and start).
3. If the 12-session average is above the 26-session average, the future's
   position is long; if it is below, the position is short; if they are equal or
   there are fewer than 26 closes, it is flat (long/short reversal with no
   stop-loss or profit target is our choice).
4. Use the daily timeframe: check the signal at every daily close and hold the
   position until the two averages cross the other way. The strategy is therefore
   almost always in every market, long or short.
5. Give each future an equal notional weight of 1/9 of NAV with the sign of its
   signal, so gross exposure is at most 1. Reset to these weights each day (our
   choice).

Implementation notes
* The EMAs are pandas ewm(span=N, adjust=False), which uses alpha = 2/(N+1) and
  starts at the first close. Missing values are dropped from each column first.
* The window is 260 sessions (about one year), far longer than the 26-session
  EMA needs to lose the influence of its starting value.
* The full target vector is returned on every call, so weights are reset daily.
  A flat market keeps a weight of 0; its 1/9 is not redistributed.
* Closes are the back-adjusted daily settlement prices supplied by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_SPAN = 12
SLOW_SPAN = 26
MIN_CLOSES = 26
SLICE = 1.0 / 9.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "CL=F", "NG=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "LE=F"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].dropna()
            weight = 0.0
            if len(closes) >= MIN_CLOSES:
                fast = float(closes.ewm(span=FAST_SPAN, adjust=False).mean().iloc[-1])
                slow = float(closes.ewm(span=SLOW_SPAN, adjust=False).mean().iloc[-1])
                if fast > slow:
                    weight = SLICE
                elif fast < slow:
                    weight = -SLICE
            target[ticker] = weight
        return target
