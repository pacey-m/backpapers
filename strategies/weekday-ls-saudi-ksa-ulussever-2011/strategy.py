"""Day-of-the-week long/short on the Saudi Arabia ETF (KSA).

Paper: Ulussever, T., Yumusak, I. G. and Kar, M. (2011), "The Day-of-the-Week
Effect in the Saudi Stock Exchange: A Non-Linear Garch Analysis", Journal of
Economic and Social Studies. doi:10.14706/jecoss11112

Rules (meta.json "rules"):
1. Trade only KSA, with daily decisions at the close.
2. A weight set on decision date t is executed at the next session's close, so
   it earns the return of the session after that.
3. On a decision date that falls on a Thursday, set the weight to -1.0. It
   executes at Friday's close and is short over the Monday return.
4. On decision dates that fall on Friday, Monday, Tuesday or Wednesday, set the
   weight to +1.0. The position is then long over the Tuesday, Wednesday,
   Thursday and Friday returns.
5. If a Thursday is a market holiday, set -1.0 on the last session before the
   weekend instead, using the session before the one that executes at the last
   close before Monday.
6. No other instruments are used, and uninvested cash earns nothing. The
   strategy is expected to be short about 20% of the time and long about 80%.

Implementation notes
* The weekday is the decision date's US weekday (ctx.date.day_of_week).
* Rule 5: when Thursday is an NYSE holiday, the week's last session is Friday,
  so the short must be set on Wednesday (it executes at Friday's close). The
  NYSE holiday schedule is published in advance, so on a Wednesday the strategy
  checks whether the next day is a scheduled Thursday closure: New Year's Day
  (Jan 1), Juneteenth (Jun 19, from 2022), Independence Day (Jul 4),
  Thanksgiving (always a Thursday) or Christmas (Dec 25), plus the announced
  one-off closure of 2025-01-09 (national day of mourning). Holidays that fall
  on a weekend are observed on a Friday or Monday, never on a Thursday.
* Only the Thursday-holiday case is adjusted, as the rules say. In a week where
  Friday is closed (e.g. Good Friday) a Thursday decision is still -1.0, as
  rule 3 states literally.
* The target is +1.0 or -1.0. When KSA is already held on the target side the
  strategy returns None (keep the position, letting it drift with its price)
  instead of re-sending the same weight every day, to avoid needless trading.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0
THURSDAY = 3
WEDNESDAY = 2
ONE_OFF_CLOSURES = {pd.Timestamp("2025-01-09")}


def _is_thursday_holiday(day: pd.Timestamp) -> bool:
    """True if ``day`` is a Thursday on which the NYSE is scheduled to be closed."""
    if day.day_of_week != THURSDAY:
        return False
    if day.normalize() in ONE_OFF_CLOSURES:
        return True
    m, d = day.month, day.day
    if (m, d) in {(1, 1), (7, 4), (12, 25)}:
        return True
    if (m, d) == (6, 19) and day.year >= 2022:
        return True
    if m == 11 and 22 <= d <= 28:  # Thanksgiving: fourth Thursday of November
        return True
    return False


class Strategy(BaseStrategy):
    universe = ["KSA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        date = pd.Timestamp(ctx.date)
        weekday = date.day_of_week
        short_day = weekday == THURSDAY or (
            weekday == WEDNESDAY and _is_thursday_holiday(date + pd.Timedelta(days=1))
        )
        target = SHORT_WEIGHT if short_day else LONG_WEIGHT

        held = float(ctx.holdings.get("KSA", 0.0))
        if held != 0.0 and (held > 0.0) == (target > 0.0):
            return None
        return {"KSA": target}
