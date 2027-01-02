"""Commodity ETFs: long overnight, reversal by day.

Paper: Wu, Z. and Pinsky, E. (2026), "Overnight and Daytime Returns in Commodity
ETFs: Do Session Anomalies Survive Trading Costs and Multiple Testing?",
Commodities 5(4), 26. doi:10.3390/commodities5040026

Rules (meta.json "rules"):
1. Trade nine ETFs: DBA, DBB, DBC, DBE, DBO, DBP, GLD, SLV and USO. Each has its
   own slice of 1/9 of NAV, long or short, so gross exposure is at most 100%
   (equal weighting of the funds is our choice; the paper runs each fund
   separately).
2. Split each NYSE session into two holding periods: overnight, from the
   regular-hours close to the next regular-hours open, and daytime, from that
   open to the same day's close (normally 09:30 to 16:00 US Eastern; early
   closes follow the exchange calendar).
3. Overnight leg: on every session, decide one minute before the close to set
   each ETF's weight to +1/9, filled at the close and held to the next open. No
   signal or condition applies to this leg.
4. Daytime signal: at each session's close, compute for each ETF the daytime
   return of that session, its close divided by its open minus 1. This is the
   most recent daytime return before the next day's session; the overnight move
   is not part of it.
5. Daytime leg (reversal): at the close, send the targets that fill at the next
   session's open and are held until that session's close. The weight is -1/9 if
   the signal return was positive, +1/9 if it was negative, and 0 (cash) if it
   was exactly zero.
6. At both the open and the close, trade each position back to its target weight,
   including small rebalancing trades when the direction does not change. No
   filters, stops or volatility scaling are used.
7. If an ETF has no valid open or close price in the signal session, its next
   daytime weight is 0 (our choice).

Implementation notes
* "close-1" fills at the session's close (overnight leg); "close" fills at the
  next session's opening price (daytime leg). Both follow early closes.
* One "1Day" bar is enough: at the "close" decision the last bar is the session
  just completed, with its regular-hours open and close. Both prices are from the
  same day, so split and dividend adjustment does not change their ratio.
* If the last bar is not from the decision's own session, there is no valid
  signal and every daytime weight is 0.
* Explicit weights are returned at every decision, so positions are traded back
  to target each time.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["DBA", "DBB", "DBC", "DBE", "DBO", "DBP", "GLD", "SLV", "USO"]
SLICE = 1.0 / len(TICKERS)


class Strategy(BaseStrategy):
    universe = list(TICKERS)
    rebalance = "I"
    decision_times = ["close-1", "close"]
    bar = "1Day"
    fields = ["open", "close"]
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if not ctx.is_close:
            # Overnight leg: filled at this session's close.
            return {t: SLICE for t in self.universe}

        # Daytime leg: filled at the next session's open.
        targets = {t: 0.0 for t in self.universe}
        if len(prices) == 0 or prices.index[-1].date() != ctx.time.date():
            return targets

        opens = prices["open"].iloc[-1]
        closes = prices["close"].iloc[-1]
        for ticker in self.universe:
            day_open = float(opens[ticker])
            day_close = float(closes[ticker])
            if not (math.isfinite(day_open) and math.isfinite(day_close)):
                continue
            if day_open <= 0.0 or day_close <= 0.0:
                continue
            if day_close > day_open:
                targets[ticker] = -SLICE
            elif day_close < day_open:
                targets[ticker] = SLICE
        return targets
