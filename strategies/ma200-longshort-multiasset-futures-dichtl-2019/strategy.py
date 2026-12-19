"""200-day moving-average long/short rule on multi-asset futures.

Paper: Dichtl, H. (2019), "Investing in the S&P 500 index: Can anything beat
the buy-and-hold strategy?", Review of Financial Economics.
doi:10.1002/rfe.1078

Rules (meta.json "rules"):
1. Universe: ZN=F, GC=F, CL=F, 6E=F, ES=F (front contracts, back-adjusted
   prices). Each market gets a slice of 20% of NAV.
2. Decide each session (daily rebalance). For each market, compute the simple
   200-session moving average of the adjusted close, including the current
   day's close.
3. If the close is above its 200-day average, the market's weight is +0.20;
   if the close is below, the weight is -0.20.
4. If fewer than 200 days of history are available for a market, its weight
   is 0.
5. Gross exposure is therefore at most 1.0. The signal is always long or
   short, so the portfolio is never in cash while all markets have enough
   history.
6. Trades execute at the next session's close at the engine's standard cost.

Implementation notes
* The SMA is a ratio-free average of back-adjusted closes. Back-adjustment
  scales earlier levels, so the close-versus-SMA comparison stays consistent
  within one ticker's series.
* A close exactly equal to its SMA gets weight 0 (the extraction notes).
* "Decide each session" is read as setting the target weights every session.
  The engine then resets each market to exactly +/-0.20 of NAV daily, which
  trims any drift. No None ("keep") is used, because the rules give a fixed
  weight rather than entry/exit conditions.
* History is counted as non-NaN closes in the window. lookback = 250 leaves
  room for the 200 closes the rule needs.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 200
SLICE = 0.20


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F", "6E=F", "ES=F"]
    rebalance = "D"
    lookback = 250

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            series = prices[t].dropna() if t in prices.columns else pd.Series(dtype=float)
            if len(series) < SMA_DAYS:
                out[t] = 0.0
                continue
            close = float(series.iloc[-1])
            sma = float(series.iloc[-SMA_DAYS:].mean())
            if close > sma:
                out[t] = SLICE
            elif close < sma:
                out[t] = -SLICE
            else:
                out[t] = 0.0
        return out
