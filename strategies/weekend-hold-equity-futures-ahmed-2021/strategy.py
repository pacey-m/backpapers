"""Weekend hold on E-mini index futures (Friday close to Monday close).

Paper: Ahmed, F. (2021), "Assessment of Capital Market Efficiency in COVID-19",
European Journal of Business Management and Research 6(3).
doi:10.24018/ejbmr.2021.6.3.839

Rules (meta.json "rules"):
1. Universe: ES=F and NQ=F, equal weight 0.5 each when invested. The rebalance
   is daily (D).
2. On each decision date, look at the weekday of the next NYSE session. If the
   next session is a Friday (normally the decision date is a Thursday), set
   target weights ES=F +0.5 and NQ=F +0.5. The trade executes at Friday's close.
3. On every other decision date, including Fridays, set both weights to 0. The
   Friday decision therefore exits at Monday's close.
4. The position is thus held from Friday close to the next session's close
   (normally Monday), so the strategy earns the Monday return. The position is
   flat on all other days.
5. If the Friday is a market holiday, no weekend position is opened that week.
   If Monday is a holiday, the exit simply occurs at the next session's close
   after Friday.
6. Gross exposure is 1.0 when invested and the strategy is in the market about
   20% of days; the rest is cash earning nothing.

Implementation notes
* "The next session is a Friday" is read from the calendar flags in ``ctx``:
  - Thursday decision: the next session is Friday exactly when Thursday is not
    the last session of its week (``not ctx.is_week_end``). If Friday is a
    holiday, Thursday is the week's last session and no position is opened.
  - Wednesday decision: the next session is Friday only when Thursday is an
    NYSE holiday and Friday is open. Thursday holidays are found from the
    standard NYSE holiday rules (New Year's Day, Juneteenth from 2022,
    Independence Day, Thanksgiving, Christmas when they fall on a Thursday),
    and Friday being open is ``not ctx.is_week_end``. Unscheduled one-off
    closures (e.g. the 2025-01-09 national day of mourning) are not covered
    by these rules, so such a week may be missed.
* Weights {0.5, 0.5} or {0, 0} are returned on every decision date; a zero
  target on an already-flat book trades nothing, so this costs nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.5
TICKERS = ["ES=F", "NQ=F"]


def _is_thursday_holiday(day: pd.Timestamp) -> bool:
    """True if ``day`` (a Thursday) is a scheduled NYSE full-day holiday."""
    m, d = day.month, day.day
    if (m, d) in ((1, 1), (7, 4), (12, 25)):
        return True
    if (m, d) == (6, 19) and day.year >= 2022:
        return True
    if m == 11 and 22 <= d <= 28:  # fourth Thursday of November
        return True
    return False


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        date = pd.Timestamp(ctx.date)
        dow = date.day_of_week  # Monday = 0 ... Friday = 4
        next_is_friday = False
        if dow == 3:  # Thursday
            next_is_friday = not ctx.is_week_end
        elif dow == 2:  # Wednesday
            thursday = date + pd.Timedelta(days=1)
            next_is_friday = _is_thursday_holiday(thursday) and not ctx.is_week_end
        w = WEIGHT if next_is_friday else 0.0
        return {t: float(w) for t in TICKERS}
