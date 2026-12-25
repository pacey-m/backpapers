"""January seasonality in high-quality corporate bonds.

Paper: Lavin, A. M. (2011), "An Empirical Investigation Of The Persistence Of
Stock And Bond Return Seasonality", Journal of Applied Business Research 16(2).
doi:10.19030/jabr.v16i2.2037

Rules (meta.json "rules"):
1. Decisions are made daily at the close. A trade decided on one session is
   filled at the next session's close.
2. For a given calendar year, define the December trigger date as the
   second-to-last weekday (Monday to Friday) of December, and the January
   trigger date as the second-to-last weekday of January. Both are computed from
   the calendar alone.
3. On each session, the target is 100% LQD if the date is on or after the
   December trigger date (in December), or if the date is in January and before
   the January trigger date. On every other date the target is 0% LQD.
4. As a result, LQD is bought at the last close of December and sold at the last
   close of January.
5. Trade only when the target changes between held and not held; otherwise make
   no change.
6. When not holding LQD, the whole portfolio is uninvested cash earning nothing.
   The strategy is out of the market about eleven months of every year. It never
   shorts or uses leverage.

Implementation notes
* Trigger dates come from a Monday-to-Friday date range over the month of the
  decision date's year, not from the price history. Exchange holidays are not
  removed, as the rules define the triggers by weekdays.
* "Held" means ctx.holdings has a positive LQD weight. The target depends only on
  the date, so a backtest that starts inside the holding window enters on its
  first decision.
* The signal uses no prices, so the lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "LQD"
WEIGHT = 1.0
ENTRY_MONTH = 12
EXIT_MONTH = 1
MONTH_DAYS = 31          # both December and January have 31 days
TRIGGER_FROM_END = 2     # second-to-last weekday


def trigger_day(year: int, month: int) -> int:
    """Day of the month of the second-to-last weekday of December or January."""
    weekdays = pd.bdate_range(
        start=pd.Timestamp(year=year, month=month, day=1),
        end=pd.Timestamp(year=year, month=month, day=MONTH_DAYS),
    )
    return int(weekdays[-TRIGGER_FROM_END].day)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        date = ctx.date
        if date.month == ENTRY_MONTH:
            want = date.day >= trigger_day(date.year, ENTRY_MONTH)
        elif date.month == EXIT_MONTH:
            want = date.day < trigger_day(date.year, EXIT_MONTH)
        else:
            want = False

        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if want == held:
            return None
        return {TICKER: WEIGHT if want else 0.0}
