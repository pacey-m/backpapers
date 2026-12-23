"""Reverse weekend effect: long corporate bonds over Mondays.

Paper: Adrangi, B. and Ghazanfari, F. (2011), "Corporate Bond Returns And
Weekday Seasonality", Journal of Applied Business Research 13(1).
doi:10.19030/jabr.v13i1.5768

Rules (meta.json "rules"):
1. Instruments: LQD and HYG, each given 50% of NAV when invested.
2. Decision runs daily on session closes. Because trades fill at the next
   session's close, decide on Thursday's close to be long from Friday's close,
   so the position earns Monday's close-to-close return.
3. Specifically, on each session that is the Thursday close (the session before
   the last session of the week), set weights to 0.5 LQD and 0.5 HYG. On the
   Friday close decision, keep the weights (no change). On the Monday close
   decision, set both weights to 0 (exit fills at Tuesday's close).
   Simplification: if holding an exact Friday-close-to-Monday-close window is
   impossible due to the fill delay, the position is entered at the decision on
   Thursday and exited at the Monday decision.
4. On all other days hold zero weights (cash, no interest).
5. If Friday or Monday is a market holiday, use the last session of the week as
   the entry-decision anchor and the first session of the next week as the exit
   anchor; the holding is expected to be out of the market about 70-80% of the
   time.

Implementation notes
* The rules are followed as written (exit decided on Monday, filled at Tuesday's
  close), not the extraction note's alternative of exiting on the Friday decision.
  The position is therefore held from Friday's close to Tuesday's close.
* "Thursday" = a Thursday session that is not the last session of its week.
  Future holidays are not visible in ``prices``, so in weeks where Friday is a
  holiday (rule 5) the entry is decided on the last session of the week
  (``ctx.is_week_end``) instead. Likewise, if Thursday was a holiday, the entry
  is decided on Friday, the last session of the week.
* On the last session of the week: if already long, keep (return ``None``);
  if not long, enter 0.5/0.5 (rule 5 anchor).
* "Monday" = the first session of a new week (Tuesday if Monday is a holiday),
  detected from the previous session's date in ``prices``: set both weights to 0.
* All other sessions: zero weights (no trade if already flat).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.5
THURSDAY = 3


class Strategy(BaseStrategy):
    universe = ["LQD", "HYG"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        long = {t: WEIGHT for t in self.universe}
        flat = {t: 0.0 for t in self.universe}
        today = prices.index[-1]
        dow = int(today.day_of_week)

        # First session of a new week (Monday, or Tuesday after a Monday holiday): exit.
        if len(prices) >= 2:
            prev = prices.index[-2]
            new_week = dow < int(prev.day_of_week) or (today - prev).days >= 7
            if new_week:
                return flat

        # Last session of the week (Friday, or the anchor if Friday is a holiday).
        if ctx.is_week_end:
            held = all(ctx.holdings.get(t, 0.0) > 0.0 for t in self.universe)
            return None if held else long

        # Thursday that is not the last session of the week: enter.
        if dow == THURSDAY:
            return long

        return flat
