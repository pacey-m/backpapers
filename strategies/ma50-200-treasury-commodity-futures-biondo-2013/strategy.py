"""50/200-day moving-average crossover, long/short, on Treasury and commodity futures.

Paper: Biondo, A. E., Pluchino, A., Rapisarda, A. and Helbing, D. (2013),
"Are Random Trading Strategies More Successful than Technical Ones?",
PLoS ONE. doi:10.1371/journal.pone.0068344

Rules (meta.json "rules"):
1. Universe: ZN=F, ZB=F, CL=F, GC=F, HG=F, ZC=F (front contracts, back-adjusted
   daily settlements).
2. Rebalance daily. On each decision date, for each market compute the
   50-session simple moving average and the 200-session simple moving average
   of the closing price series, both including the current day.
3. If SMA50 > SMA200, the market's signal is +1 (long). Otherwise the signal is
   -1 (short). Markets with fewer than 200 sessions of history get weight 0.
4. Each market's target weight is signal / 6 (equal weight), so gross exposure
   is at most 100% of NAV and it is always fully invested long or short.
5. Trades execute at the next session's close using the engine's standard
   timing. Positions are held until the crossover flips, so most days involve
   no change in target weights.

Implementation notes
* Moving averages use the back-adjusted settlement series passed in ``prices``;
  the crossover depends only on relative levels, so back-adjustment is harmless.
* Rule 5 ("held until the crossover flips") is read as: a market already held
  on the side of its current signal is kept untouched (value ``None``), so it
  drifts with its price and pays no cost. A market is traded to signal / 6 only
  when it is not held or is held on the opposite side (a flip). Returning
  ``None`` for the whole portfolio when nothing changes.
* A market with fewer than 200 valid (non-NaN) closes in the window, or a NaN
  close on the decision date, gets weight 0 (the others keep their 1/6 slices).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST = 50
SLOW = 200
N_MARKETS = 6
SLICE = 1.0 / N_MARKETS


class Strategy(BaseStrategy):
    universe = ["ZN=F", "ZB=F", "CL=F", "GC=F", "HG=F", "ZC=F"]
    rebalance = "D"
    lookback = 250

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            held = float(ctx.holdings.get(t, 0.0))
            target = 0.0
            if t in prices.columns:
                col = prices[t]
                series = col.dropna()
                if len(series) >= SLOW and pd.notna(col.iloc[-1]):
                    sma_fast = float(series.iloc[-FAST:].mean())
                    sma_slow = float(series.iloc[-SLOW:].mean())
                    target = SLICE if sma_fast > sma_slow else -SLICE
            if target != 0.0 and held * target > 0.0:
                out[t] = None  # already on the signal's side: hold as is
            elif target == 0.0 and held == 0.0:
                out[t] = 0.0
            else:
                out[t] = float(target)
                changed = True
        if not changed:
            return None
        return out
