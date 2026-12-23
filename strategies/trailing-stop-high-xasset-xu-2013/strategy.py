"""Sell on a percentage of the historical high (trailing stop) across futures.

Paper: Xu, Z. Q. and Zhou, X. Y. (2013), "Optimal stopping under probability
distortion", The Annals of Applied Probability. doi:10.1214/11-aap838

Rules (meta.json "rules"):
1. Universe: ES=F, ZN=F, GC=F, CL=F, 6E=F, ZS=F. Each market has its own state,
   either flat or long. The strategy runs on daily closes and is called every
   session.
2. Build a cumulative return index for each market from its daily close-to-close
   returns (back-adjusted prices, so use returns, not price levels).
3. Entry: if the market is flat and today's index value is above the maximum
   index value of the previous 100 sessions, go long. The order executes at the
   next close per engine convention.
4. While long, track the highest index value since entry. Exit when today's
   index value is at or below 90% of that highest value (a 10% trailing stop).
   Then go flat.
5. After an exit, a new entry needs a fresh 100-day breakout as above. Re-entry
   on the same day as the exit is not allowed.
6. Weights: each market in a long position gets weight +1/6 of NAV. Flat markets
   get 0. Gross exposure is at most 1. No shorts. Idle capital stays in cash and
   earns nothing.
7. On days with no entry or exit, keep the current positions unchanged. Expect
   to be out of each market a substantial part of the time, roughly 40-50%.

Implementation notes
* The flat/long state of each market is read from ``ctx.holdings`` (a market is
  long when it has a positive holding), as the engine recommends, rather than
  replayed from the window, so the state always matches the real portfolio.
* "Highest index value since entry" is the maximum of the index over the
  sessions from ``ctx.entry_date`` (the session the position was opened,
  inclusive) to today. If the entry is older than the window (lookback = 700
  sessions), the maximum over the whole window is used.
* The cumulative return index is built by compounding daily returns of the
  non-missing closes; markets with fewer than 101 priced sessions are skipped
  (no entry). Entry needs a strict breakout above the prior 100 index values.
* The stop is checked on daily closes only (a close-based stop).
* Held positions with no exit are returned as ``None`` (kept, not rebalanced),
  so they drift with prices; if nothing fires on any market the method returns
  ``None``.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

BREAKOUT = 100
STOP_FRACTION = 0.90
WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "GC=F", "CL=F", "6E=F", "ZS=F"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            held = ctx.holdings.get(t, 0.0) > 0.0
            series = prices[t].dropna()
            if len(series) < 2:
                out[t] = None if held else 0.0
                continue
            index = (1.0 + series.pct_change().fillna(0.0)).cumprod()
            today = float(index.iloc[-1])

            if held:
                entered = ctx.entry_date.get(t)
                since = index if entered is None else index[index.index >= entered]
                if len(since) == 0:
                    since = index
                high = float(since.max())
                if today <= STOP_FRACTION * high:
                    out[t] = 0.0
                    changed = True
                else:
                    out[t] = None
            else:
                if len(index) < BREAKOUT + 1:
                    out[t] = 0.0
                    continue
                prior_max = float(index.iloc[-(BREAKOUT + 1):-1].max())
                if today > prior_max:
                    out[t] = WEIGHT
                    changed = True
                else:
                    out[t] = 0.0

        if not changed:
            return None
        return out
