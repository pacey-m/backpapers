"""2% filter rule on commodity and Treasury futures.

Paper: Sweeney, R. J. (1986), "Beating the Foreign Exchange Market", The Journal
of Finance 41(1), 163-182. doi:10.1111/j.1540-6261.1986.tb04497.x
(The paper studies exchange rates; meta.json transfers the rule to futures.)

Rules (meta.json "rules"):
1. Universe: ten futures (CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, ZN=F,
   ZB=F). Decisions are made on every session using daily closes (settlements)
   of the back-adjusted front-contract series.
2. For each market, on each decision date, run the filter state machine
   separately over all the closes visible to the strategy (up to about 700
   sessions), in date order, ignoring missing values. Start in the neutral state
   with the running high and running low both equal to the first close.
3. Neutral state: update the running high and low with the new close. If the
   close is at least 2% above the running low (close >= low * 1.02), switch to
   long and set the running high to this close. Otherwise, if the close is at
   least 2% below the running high (close <= high * 0.98), switch to short and
   set the running low to this close.
4. Long state: update the running high with the new close (the highest close
   since the long signal). If close <= high * 0.98, switch to short and set the
   running low to this close.
5. Short state: update the running low with the new close (the lowest close since
   the short signal). If close >= low * 1.02, switch to long and set the running
   high to this close.
6. Target weight of each market: +0.10 if its state is long, -0.10 if short, 0 if
   still neutral or if it has no price data. Gross exposure is therefore at most
   1.0, and unused weight is not redistributed.
7. Trade only when a signal changes: if every market's state on the decision date
   equals its state on the previous session (computed in the same pass), return
   'no change'. If any market's state differs, or the strategy holds no
   positions yet, set all ten markets to their target weights.
8. After the initial signal each market is always either long or short.

Implementation notes
* lookback = 700 sessions. The filter is restarted from the first row of the
  window on every decision date.
* The "previous session" state is the state before the last row of the window is
  processed, from the same pass.
* A missing, zero or negative close is skipped: it leaves the state and the
  running extremes unchanged. The "first close" is the first positive one.
* "Holds no positions yet" means ctx.holdings has no non-zero weight.
* The 2% thresholds are ratios of the back-adjusted series.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

UP_FILTER = 1.02
DOWN_FILTER = 0.98
SLICE = 0.10

NEUTRAL = 0
LONG = 1
SHORT = -1


def _filter_states(closes: list[float]) -> tuple[int, int]:
    """Return the filter state on the previous row and on the last row."""
    state = NEUTRAL
    previous = NEUTRAL
    high: float | None = None
    low: float | None = None
    for close in closes:
        previous = state
        if not math.isfinite(close) or close <= 0.0:
            continue
        if high is None or low is None:
            high = close
            low = close
        if state == NEUTRAL:
            high = max(high, close)
            low = min(low, close)
            if close >= low * UP_FILTER:
                state = LONG
                high = close
            elif close <= high * DOWN_FILTER:
                state = SHORT
                low = close
        elif state == LONG:
            high = max(high, close)
            if close <= high * DOWN_FILTER:
                state = SHORT
                low = close
        else:
            low = min(low, close)
            if close >= low * UP_FILTER:
                state = LONG
                high = close
    return previous, state


class Strategy(BaseStrategy):
    universe = [
        "CL=F",
        "NG=F",
        "GC=F",
        "HG=F",
        "ZC=F",
        "ZS=F",
        "ZW=F",
        "LE=F",
        "ZN=F",
        "ZB=F",
    ]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        targets: dict[str, float] = {}
        changed = False
        for ticker in self.universe:
            if ticker not in prices.columns:
                targets[ticker] = 0.0
                continue
            previous, state = _filter_states(prices[ticker].to_numpy(dtype=float).tolist())
            targets[ticker] = SLICE * state
            if state != previous:
                changed = True

        holds_nothing = not any(ctx.holdings.values())
        if changed or holds_nothing:
            return targets
        return None
