"""Moving-average crossover trend following with hysteresis across futures.

Paper: Zakamulin, V. and Giner, J. (2022), "Optimal Trend-Following With
Transaction Costs", International Review of Financial Analysis.
doi:10.1016/j.irfa.2023.102928

Rules (meta.json "rules"):
1. Universe: ES=F, ZN=F, ZB=F, CL=F, GC=F, HG=F, ZC=F, 6E=F, 6J=F. Each market
   gets a risk slice of 1/9 of NAV notional.
2. Daily on each session, build a return index for each market by cumulating its
   daily returns, since prices are back-adjusted. Compute the 50-day and the
   200-day simple moving average of this index.
3. Compute the gap g = SMA50 / SMA200 - 1.
4. State per market: if g > +0.5%, go long (+1). If g < -0.5%, go short (-1).
   If |g| <= 0.5%, keep the previous state (hysteresis). The first state is long
   if g > 0, otherwise short.
5. Target weight per market = state / 9, so the gross is at most 1.0. Rebalance
   daily, trading only when the state changes.

Implementation notes
* The return index is the cumulative product of (1 + daily return) over the
  window, starting at 1. Its SMA ratio does not depend on the back-adjustment
  scale.
* The previous state is not stored on ``self``. It is read from the sign of
  ``ctx.holdings``: a long position means +1 and a short position means -1. A
  market with no position has no previous state yet, so the "first state" rule
  applies: long if g > 0, otherwise short.
* "Trading only when the state changes": when the new state equals the sign of
  the held position, the ticker gets ``None``. It is kept untouched and drifts
  with its price. If no market changes, the method returns ``None``.
* A market with fewer than 200 priced sessions in the window, or with a
  non-finite gap, gets weight 0, as the extraction notes ask.
* ``ctx.holdings`` does not include an order that has not executed yet. On the
  session right after a flip, the held sign can still be the old one. If g is
  outside the band, the same new target is sent again. If g is back inside the
  band, the held (old) state is kept. This is the simplest reading available
  without keeping state between calls.
* lookback = 260 sessions, more than the 200 needed for the long average.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WINDOW = 50
LONG_WINDOW = 200
BAND = 0.005
N_MARKETS = 9
SLICE = 1.0 / N_MARKETS


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "ZB=F", "CL=F", "GC=F", "HG=F", "ZC=F", "6E=F", "6J=F"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            px = prices[t].dropna()
            held = float(ctx.holdings.get(t, 0.0))
            prev = 1 if held > 0 else (-1 if held < 0 else 0)

            if len(px) < LONG_WINDOW:
                out[t] = 0.0
                changed = changed or prev != 0
                continue

            index = (1.0 + px.pct_change().fillna(0.0)).cumprod()
            sma_short = float(index.iloc[-SHORT_WINDOW:].mean())
            sma_long = float(index.iloc[-LONG_WINDOW:].mean())
            gap = sma_short / sma_long - 1.0 if sma_long > 0 else float("nan")
            if not math.isfinite(gap):
                out[t] = 0.0
                changed = changed or prev != 0
                continue

            if gap > BAND:
                state = 1
            elif gap < -BAND:
                state = -1
            elif prev != 0:
                state = prev
            else:
                state = 1 if gap > 0 else -1

            if state == prev:
                out[t] = None
            else:
                out[t] = float(state) * SLICE
                changed = True

        return out if changed else None
