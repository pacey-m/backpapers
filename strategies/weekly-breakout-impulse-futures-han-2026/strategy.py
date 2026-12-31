"""30-week average breakout with a 5-day average exit on futures.

Paper: 韩英善 (2026), "FHAT Technical Note 066: Impulse Duration and Post-Peak
Drawdowns After Weekly Moving-Average Breakouts in 3X ETFs", Zenodo.
doi:10.5281/zenodo.24036762

Rules (meta.json "rules"):
1. For each of the 11 futures, compute on every session t a dynamic 30-week
   moving average: the simple mean of 30 values, namely the close of day t
   (standing for the current week) and the last close of each of the 29
   preceding calendar weeks.
2. Entry (long only): a breakout occurs on day t when the close of t is above
   that day's 30-week average and the close of the previous session was at or
   below the previous session's own 30-week average, computed the same way as of
   that session (our choice of first-day definition). If the market is not
   already held, buy it on that signal.
3. Exit: from the session after the breakout signal onward (our choice), sell a
   held market on the first day its close is below its 5-day simple moving
   average of daily closes, including that day (our choice of simple, inclusive
   average). There is no other stop, target or time limit, and re-entry needs a
   new breakout.
4. Each held market has a long notional weight of 1/11 of NAV and each market not
   held has zero, so gross exposure is at most 100% (our choice). Decide daily at
   the close, return 'no change' on days with no entry or exit, and otherwise set
   every held market to 1/11.

Implementation notes
* Calendar weeks run Monday to Sunday. A completed week's close is its last
  available session; the current week contributes only the close of the day
  being evaluated. The previous session's average is computed the same way on
  the data ending at that session.
* A signal needs the current week plus at least 29 prior weeks of data.
* Whether a market is held is read from ctx.holdings. A held market is only
  checked for an exit, so it cannot exit and re-enter on the same day. The
  strategy starts flat and enters only on fresh crosses.
* The exit is a close-based signal; orders fill at the engine's execution lag.
* A market with no price on the decision date keeps its position unchanged.
  "Previous session" means the previous session on which that market has a price.
* lookback = 200 sessions (about 40 weeks) covers the 31 calendar weeks needed
  for both averages.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WEEKS = 30
EXIT_DAYS = 5
SLICE = 1.0 / 11.0


def _weekly_average(closes: pd.Series) -> float:
    """Dynamic 30-week average as of the last row of ``closes`` (NaN if too short)."""
    weekly = closes.groupby(closes.index.to_period("W-SUN")).last()
    if len(weekly) < WEEKS:
        return math.nan
    return float(weekly.iloc[-WEEKS:].mean())


def _is_breakout(closes: pd.Series) -> bool:
    """True if the last close crossed above its 30-week average on that day."""
    if len(closes) < 2:
        return False
    average = _weekly_average(closes)
    previous_average = _weekly_average(closes.iloc[:-1])
    if math.isnan(average) or math.isnan(previous_average):
        return False
    return bool(closes.iloc[-1] > average and closes.iloc[-2] <= previous_average)


def _is_exit(closes: pd.Series) -> bool:
    """True if the last close is below its 5-day average, that day included."""
    if len(closes) < EXIT_DAYS:
        return False
    return bool(closes.iloc[-1] < closes.iloc[-EXIT_DAYS:].mean())


class Strategy(BaseStrategy):
    universe = [
        "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F",
        "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F",
    ]
    rebalance = "D"
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        target: dict[str, float | None] = {}
        changed = False
        for ticker in self.universe:
            held = ctx.holdings.get(ticker, 0.0) != 0.0
            column = prices[ticker]
            if pd.isna(column.iloc[-1]):
                target[ticker] = None
                continue
            closes = column.dropna()
            if held:
                if _is_exit(closes):
                    target[ticker] = 0.0
                    changed = True
                else:
                    target[ticker] = SLICE
            elif _is_breakout(closes):
                target[ticker] = SLICE
                changed = True

        if not changed:
            return None
        return target
