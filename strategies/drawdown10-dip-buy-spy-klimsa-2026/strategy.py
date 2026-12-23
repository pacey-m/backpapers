"""Buy SPY at a 10% drawdown, exit at a new high.

Paper: Klimsa, J. (2026), "Buying the Dip versus Holding and Trend Following:
Evidence from the S&P 500, 1999-2026", SSRN working paper.
doi:10.2139/ssrn.7813878

Rules (meta.json "rules"):
1. Each session, take SPY's adjusted closes in the available history window
   (about 700 sessions) and compute the running maximum of the close.
2. Find the most recent session on which the close equalled the running maximum
   (a new high within the window). Call that high H.
3. If the lowest close since that session (inclusive of today) is at or below
   0.90 * H, the dip condition is active: hold SPY with weight 1.0.
4. Otherwise (no 10% drop since the last high, or today is itself a new high)
   hold weight 0 (cash).
5. The position therefore opens on the first close 10% or more below the high,
   stays open while the price recovers, and closes on the first close that makes
   a new high. Orders fill at the next session's close per the engine.
6. Expected to be invested only a small share of days (roughly 5-20%) and in
   cash the rest of the time.

Implementation notes
* Stateless: the dip condition is recomputed from the window every session.
  The running maximum starts at the first row of the window (lookback = 700).
* "Equal to the running maximum" uses a tiny relative tolerance (1e-9) to absorb
  floating-point noise in adjusted closes.
* To avoid re-trading the drifted position every day, the strategy returns
  ``None`` (no change) when the target state (invested or flat) matches what is
  already held according to ``ctx.holdings``; it returns 1.0 to enter and 0.0
  to exit. A single fully invested asset stays at ~100% of NAV, so this matches
  "hold SPY with weight 1.0".
* Signals use daily closes only.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
DIP = 0.10
WEIGHT = 1.0
TOL = 1e-9


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        if close.empty:
            return None
        values = close.to_numpy(dtype=float)
        running_max = close.cummax().to_numpy(dtype=float)
        at_high = values >= running_max * (1.0 - TOL)
        last_high = int(at_high.nonzero()[0][-1])
        high = float(running_max[last_high])
        lowest_since = float(values[last_high:].min())
        active = lowest_since <= (1.0 - DIP) * high

        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if active and not held:
            return {TICKER: WEIGHT}
        if not active and held:
            return {TICKER: 0.0}
        return None
