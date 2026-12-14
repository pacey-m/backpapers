"""Overnight drift in equity index ETFs (JSE opening-gap proxy).

Paper: Bolton, L. and Nadarajah, S. (2026), "Opening price gaps in the JSE All
Share Index: overnight drift and tests of calendar effects", Cogent Economics &
Finance. doi:10.1080/23322039.2026.2772143

Rules (meta.json "rules"):
1. Universe: EZA and SPY, each with an equal weight of 50% of NAV when held.
2. Use 1-minute data aggregated to daily bars. The strategy decides at
   'close-1' (15:59 ET) on every regular session and, by decision rule, holds
   the position overnight.
3. At the close-1 decision, set target weights of +0.5 for EZA and +0.5 for
   SPY. The orders fill one minute later, at the close.
4. At the first decision of the next session, at 09:30 or the first available
   time of day, set both weights to 0 to exit at the open. The exit fills one
   minute later.
5. No shorting and no leverage; the position is flat during regular hours.
6. Sessions are run on every US trading day, including Fridays, so weekends
   and holidays are held through.

Implementation notes
* decision_times = ["09:31", "close-1"]. The engine accepts decision times
  from 09:31 onward, so 09:31 is "the first available time of day" (rule 4);
  the exit fills one minute later, at the minute ending 09:32. "close-1" fills
  at the close, early-close days included.
* bar = "1Day" (rule 2); the rules use no price signal, so prices are not read.
* Morning decision: if anything is held, close it; otherwise return None.
  Close-1 decision: if flat, buy 50%/50%; if already holding (only possible
  if a morning exit did not happen), return None so the position is not
  rebalanced (no extra rule is added).
* The morning/close decision is told apart by ctx.time (before or after noon ET).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["EZA", "SPY"]
    rebalance = "I"
    decision_times = ["09:31", "close-1"]
    bar = "1Day"
    fields = ["close"]
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = any(abs(w) > 0.0 for w in ctx.holdings.values())
        is_morning = ctx.time is not None and ctx.time.hour < 12
        if is_morning:
            if held:
                return {t: 0.0 for t in self.universe}
            return None
        if held:
            return None
        return {t: WEIGHT for t in self.universe}
