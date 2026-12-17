"""St. Patrick's Day sentiment effect (US and Australian equities).

Paper: Bai, M., Qin, Y., Spence, E. and Guo, Z. (2026), "Is There a 'Luck of
the Irish' Sentiment Effect?", Accounting and Finance. doi:10.1111/acfi.70313

Rules (meta.json "rules"):
1. Universe: SPY and EWA, each with a 50% slice of NAV when invested.
2. The strategy decides daily. The return to capture is the close-to-close
   return of March 17 (the holiday session), or of the next session if March 17
   falls on a weekend or market holiday.
3. Because trades execute at the next session's close, buy at the close of the
   session before the target session: on the last session before March 17 (the
   decision day is the session whose next session is the target day), set
   weights to 0.5 SPY and 0.5 EWA.
4. On the decision day equal to the target session's close, set both weights to
   0, which sells at the close of the next session. Concretely: hold from the
   close before the target day to the close of the target day. Decide to enter
   on the session before the target session and to exit on the target session.
5. If March 17 falls on a weekend, use the first NYSE session after March 17 as
   the target session.
6. At all other times hold cash (weights 0). Expected to be invested about 1
   day a year, so out of the market more than 99% of the time.

Implementation notes
* Ambiguity: rules 3-4 name decision days (enter on T-1, exit on T) that,
  with the engine's next-close fill, would hold from close T to close T+1 and
  miss the target day. Rules 2 and 4 ("Concretely: hold from the close before
  the target day to the close of the target day") state the intended holding
  period, so we follow it: the entry decision is taken two sessions before the
  target T (filling at the close of T-1) and the exit decision one session
  before T (filling at the close of T). The position therefore earns exactly
  the close-to-close return of T.
* Target session T = the first weekday on or after March 17. No NYSE holiday
  can fall in that window: Good Friday is never earlier than March 20 and T is
  at most March 19, and there are no other March market holidays. Unscheduled
  closures are ignored.
* Sessions between the decision date and T are counted as weekdays
  (np.busday_count), which equals NYSE sessions in early/mid March.
* All other days return zero weights (cash); re-sending zeros while flat
  trades nothing.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.5
TARGET_MONTH = 3
TARGET_DAY = 17
ENTRY_SESSIONS_BEFORE = 2   # decide here -> fill at close of T-1
EXIT_SESSIONS_BEFORE = 1    # decide here -> fill at close of T


def _target_session(year: int) -> np.datetime64:
    """First weekday on or after March 17 of ``year``."""
    day = np.datetime64(f"{year:04d}-03-17", "D")
    return np.busday_offset(day, 0, roll="forward")


class Strategy(BaseStrategy):
    universe = ["SPY", "EWA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        today = np.datetime64(ctx.date.date(), "D")
        target = _target_session(ctx.date.year)
        if today >= target:
            return flat
        sessions_to_target = int(np.busday_count(today, target))
        if sessions_to_target == ENTRY_SESSIONS_BEFORE:
            return {t: SLICE for t in self.universe}
        return flat
