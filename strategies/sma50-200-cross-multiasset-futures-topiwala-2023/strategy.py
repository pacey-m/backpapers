"""SMA 50/200 crossover long/short on multi-asset futures.

Paper: Topiwala, P. (2023), "Surviving Black Swans II: Timing the 2020-2022
Roller Coaster", Journal of Risk and Financial Management 16(2), 106.
doi:10.3390/jrfm16020106

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, ZN=F, ZB=F, GC=F, CL=F, ZC=F, 6E=F (front-month,
   back-adjusted series). Rebalance daily at the close of each session; trades
   execute at the next session's close.
2. For each market compute SMA50 and SMA200 of the daily adjusted closes,
   including the current day. Skip a market until it has 200 observations of
   history.
3. Signal: if SMA50 > SMA200 the market is long (+1); otherwise it is short (-1).
4. Weight each market +1/8 if long and -1/8 if short, so gross exposure is 1.0
   once all eight markets have a signal. A market without enough history gets
   weight 0, and its slice stays in cash.
5. Positions are held until the signal flips, so the target weights are
   recomputed each day and the weights only change when a crossover occurs.
   There is no leverage or stop-loss.

Implementation notes
* Rule 5 is read as entry/exit logic: when a market's current position already
  has the sign of its signal, its value is None (kept and left to drift, no
  trade). A market is traded to +/-1/8 only when it is entered or its signal
  flips. Drifted positions are therefore not reset to exactly 1/8 each day.
* SMA50 equal to SMA200 counts as "otherwise", i.e. short.
* SMAs are compared on back-adjusted levels; only their ordering is used, and
  the comparison works even if a back-adjusted level is non-positive.
* History is counted as non-NaN closes in the window (lookback 260 rows).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST = 50
SLOW = 200
SLICE = 1.0 / 8.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "ZN=F", "ZB=F", "GC=F", "CL=F", "ZC=F", "6E=F"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        out: dict[str, float | None] = {}
        for t in self.universe:
            closes = prices[t].dropna()
            if len(closes) < SLOW:
                out[t] = 0.0
                continue
            sma_fast = float(closes.iloc[-FAST:].mean())
            sma_slow = float(closes.iloc[-SLOW:].mean())
            signal = 1.0 if sma_fast > sma_slow else -1.0
            held = float(ctx.holdings.get(t, 0.0))
            if held * signal > 0.0:
                out[t] = None  # same side as the signal: keep the position
            else:
                out[t] = signal * SLICE
        return out
