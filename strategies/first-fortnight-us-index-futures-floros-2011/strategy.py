"""First-fortnight effect on US equity index futures (ES and NQ).

Paper: Floros, C. (2011), "On the relationship between weather and stock market
returns", Studies in Economics and Finance. doi:10.1108/10867371111110525
(The paper studies the Portuguese PSI 20 with a GARCH model and reports a
trading-month effect. This long-in-the-first-fortnight rule on US index futures
is derived from that finding, not taken from the paper.)

Rules (meta.json "rules"):
1. Universe: ES=F and NQ=F. Decide daily on each NYSE session close.
2. Define the entry session as the last NYSE session of each calendar month,
   and the exit session as the first session on or after the 15th of the
   following month.
3. On each decision date d: set the target weight to +0.5 for ES=F and +0.5
   for NQ=F if d is the last session of its month, or if d lies between that
   month-end and the exit session of the next month (strictly before the exit
   session). Otherwise set both weights to 0.
4. On the exit session itself the target is 0, so the position is closed at
   the next session's close (engine execution lag). Under this convention the
   position is therefore held until just after the exit session.
5. Between the exit session and the next month-end session, stay flat (cash,
   no interest).
6. No leverage beyond total gross 1.0, no shorts, no stops. Expected to be out
   of the market about 40-50% of the time.

Implementation notes
* The calendar window comes from ctx: d is "in" if ctx.is_month_end, or if d's
  day of month is below 15. Every session of a month dated before the 15th
  falls after the previous month-end and strictly before the first session on
  or after the 15th (the exit session), so this matches rule 3 exactly. The
  month-end session is always on or after the 28th, so it never collides with
  the exit test.
* Only the calendar is needed, never price levels, so the back-adjustment of
  the futures prices plays no role. lookback is kept small.
* The extraction notes ask to start flat when the history does not include the
  prior month-end. That case cannot arise here: the window always holds the
  previous month-end. The engine's forced first decision, two sessions before
  2018-01-01, falls after the 15th and is not a month-end, so it is flat anyway.
* Entry/exit handling: the long position is opened at +0.5/+0.5 on entry and
  then kept (returned as None) while the window lasts, so it drifts with prices
  instead of being re-balanced to exactly 0.5 every session. It is also opened
  if the window is active and the position is missing. On a flat day with
  nothing held, None is returned (nothing to trade).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["ES=F", "NQ=F"]
WEIGHT = 0.5
EXIT_DAY = 15


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        in_window = ctx.is_month_end or ctx.date.day < EXIT_DAY
        held = [t for t in TICKERS if ctx.holdings.get(t, 0.0) != 0.0]

        if in_window:
            if len(held) == len(TICKERS):
                return None  # keep the open position
            return {t: WEIGHT for t in TICKERS}

        if held:
            return {t: 0.0 for t in TICKERS}  # exit session or later: go flat
        return None  # already flat
