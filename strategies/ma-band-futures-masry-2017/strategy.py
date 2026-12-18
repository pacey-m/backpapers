"""1%-band price vs 50-day moving average, long/short on multi-asset futures.

Paper: Masry, M. (2017), "The Impact of Technical Analysis on Stock Returns in
an Emerging Capital Markets (ECM's) Country: Theoretical and Empirical Study",
International Journal of Economics and Finance 9(3), 91-107.
doi:10.5539/ijef.v9n3p91

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, ZN=F, GC=F, CL=F, 6E=F (front contracts, back-adjusted
   daily closes). Decide daily at each session close.
2. For each future compute P, the latest close, and MA50, the simple average of
   the last 50 daily closes including today. Skip a future until it has 50 closes.
3. Buy signal: P*(1-0.01) > MA50, i.e. P is more than 1% above MA50
   approximately. Sell signal: P*(1+0.01) < MA50. These two conditions are the
   paper's rule with the 1-day average equal to the price.
4. State per future: +1 (long), -1 (short) or 0 (flat). On a buy signal set the
   state to +1, on a sell signal set it to -1. If neither signal is active
   (price inside the band), keep the previous state (return no change). The
   state starts at 0 and stays 0 until the first signal.
5. Weights: each future's target weight is state/6 (equal weights, gross
   exposure at most 1.0). Futures with state 0 get weight 0 and the remaining
   capital stays unallocated.
6. Expected to be flat only until the first band breach, then always in a long
   or short position, since inside-band days keep the previous position.

Implementation notes
* The per-future state is read from ``ctx.holdings`` (sign of the current
  weight; 0 when not held), so no state is kept on ``self``.
* A future is traded only when a signal changes its state: it is set to
  state/6. When the signal confirms the state it already has, or the price is
  inside the band, the position is kept as is (value ``None``) and drifts with
  its price, like any entry/exit strategy. If no future changes, ``None`` is
  returned. (Simplest reading of "keep the previous state"; it avoids daily
  re-sizing trades that the rules do not ask for.)
* Guard: if P or MA50 is non-positive or not finite (e.g. CL in April 2020 on a
  back-adjusted series), there is no signal for that future that day.
* lookback = 60 sessions, enough for the 50-close average.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MA_WINDOW = 50
BAND = 0.01
UNIVERSE = ["ES=F", "NQ=F", "ZN=F", "GC=F", "CL=F", "6E=F"]
SLICE = 1.0 / len(UNIVERSE)


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "D"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            closes = prices[t].dropna()
            held = float(ctx.holdings.get(t, 0.0))
            state = 1 if held > 0 else (-1 if held < 0 else 0)
            out[t] = None
            if len(closes) < MA_WINDOW:
                continue
            p = float(closes.iloc[-1])
            ma = float(closes.iloc[-MA_WINDOW:].mean())
            if not (math.isfinite(p) and math.isfinite(ma)) or p <= 0.0 or ma <= 0.0:
                continue
            if p * (1.0 - BAND) > ma:
                new_state = 1
            elif p * (1.0 + BAND) < ma:
                new_state = -1
            else:
                continue
            if new_state != state:
                out[t] = float(new_state) * SLICE
                changed = True
        return out if changed else None
