"""Thursday long on crude oil and copper futures (day-of-week anomaly).

Paper: Borowski, K. (2015), "Analysis of Selected Seasonality Effects in Market
of Rubber Future Contracts Quoted on Tokyo Commodity Exchange", International
Journal of Economics and Finance 7(9), 15-30. doi:10.5539/ijef.v7n9p15

Rules (meta.json "rules"):
1. Decide daily at each session close, with rebalance D.
2. On each Wednesday close (a session whose next session is a Thursday), set
   target weights +0.5 for CL=F and +0.5 for HG=F. The trade executes at the
   next session's close, so the position is entered at Thursday's close under
   the engine's timing; the code must be written to align with the paper's
   intent as closely as the engine allows.
3. To capture the Thursday return, the code instead decides on Tuesday's close
   and sets +0.5 in each of CL=F and HG=F, which fills at Wednesday's close. On
   Wednesday's close it keeps the weights unchanged, and on Thursday's close it
   sets both weights to 0. This yields exposure from Wednesday close to
   Thursday close.
4. On every other day, hold zero weight in both futures.
5. If Wednesday or Thursday is not a session because of a holiday, treat the
   Thursday as missing and skip that week (flat). Gross exposure is at most 1.0.

Implementation notes
* Rule 3 (the Tuesday-decision version) is implemented, as the extraction notes
  ask; rule 2's first sentence is superseded by it. "Tuesday" is read as "the
  session before a Wednesday" (normally Tuesday; Monday if Tuesday is a holiday).
* The entry fires on a decision date whose next session is a Wednesday that is
  immediately followed by a Thursday session. Wednesday decisions return None
  (keep), every other decision (Thursday included) returns 0 for both futures.
* Knowing the upcoming sessions needs the NYSE calendar, which is published in
  advance but not passed to the strategy. The Wednesday/Thursday NYSE closures
  are reproduced by rule: New Year's Day (Jan 1), Juneteenth (Jun 19, from
  2022), Independence Day (Jul 4), Thanksgiving (fourth Thursday of November),
  Christmas (Dec 25), plus the announced special closings 2018-12-05 and
  2025-01-09. A future unscheduled closing not in this list would not be
  anticipated.
* Prices are not needed for the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.5
TICKERS = ["CL=F", "HG=F"]
SPECIAL_CLOSINGS = {pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09")}
ONE_DAY = pd.Timedelta(days=1)


def _is_wed_thu_holiday(d: pd.Timestamp) -> bool:
    """NYSE full-day closures that can fall on a Wednesday or Thursday."""
    if d in SPECIAL_CLOSINGS:
        return True
    m, day = d.month, d.day
    if (m, day) in {(1, 1), (7, 4), (12, 25)}:
        return True
    if (m, day) == (6, 19) and d.year >= 2022:
        return True
    if m == 11 and d.day_of_week == 3 and 22 <= day <= 28:
        return True
    return False


def _is_session(d: pd.Timestamp) -> bool:
    return d.day_of_week < 5 and not _is_wed_thu_holiday(d)


def _next_session(d: pd.Timestamp) -> pd.Timestamp:
    nxt = d + ONE_DAY
    while not _is_session(nxt):
        nxt = nxt + ONE_DAY
    return nxt


class Strategy(BaseStrategy):
    universe = ["CL=F", "HG=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = ctx.date.normalize()
        if t.day_of_week == 2:  # Wednesday close: keep the position entered today
            return None

        nxt = _next_session(t)
        enter = (
            nxt.day_of_week == 2
            and (nxt - t).days <= 2
            and _next_session(nxt) == nxt + ONE_DAY
        )
        w = WEIGHT if enter else 0.0
        return {tk: float(w) for tk in TICKERS}
