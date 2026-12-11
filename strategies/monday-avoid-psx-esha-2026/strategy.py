"""Monday-avoidance calendar rule (Pakistan Stock Exchange evidence, EM ETF proxy).

Paper: Esha and Nizar Ul Haq (2026), "Islamic versus Conventional Equity Index
Dynamics on the Pakistan Stock Exchange: Volatility Regimes, Asymmetry, and
Calendar Effects, 2012-2024", Insights (Bhalwal) International Journal of
Humanities, Management and Social Sciences 3(8), 162-178. doi:10.68156/h5a9wt15

Rules (meta.json "rules"):
1. Universe: one ETF, EEM. The portfolio is either 100% long EEM or 100% cash
   (uninvested cash earns nothing).
2. The strategy is called on every session (rebalance D). Orders fill at the
   next session's close.
3. Goal: be flat over the return interval from the last session of each week
   (normally Friday close) to the first session of the next week (normally
   Monday close), and long at all other times.
4. On each decision date, look at the weekday of that date. If it is a
   Thursday, set the target weight of EEM to 0. The sale then fills at
   Friday's close, so the portfolio is flat over the weekend and over Monday.
5. On every other weekday (Monday, Tuesday, Wednesday, Friday), set the target
   weight of EEM to 1.0. A Friday decision buys back at Monday's close; on
   Monday to Wednesday the target simply stays at 1.0, so no trade occurs.
6. No leverage, no short positions, no other filters.

Implementation notes
* The rule uses only the decision date's weekday (ctx.date.day_of_week == 3 is
  Thursday). Holiday weeks are not special-cased, as the meta deviations state:
  - Thursday holiday: no exit decision that week, so EEM is held through the
    weekend.
  - Friday holiday: the Thursday sale fills at Monday's close. Monday's
    decision then sets the target back to 1.0, which buys at Tuesday's close.
  Either way the flat period moves by a session or two.
* A 100% EEM position stays at 100% of NAV as the price drifts, and a flat
  position stays at 0. Re-sending the same target therefore trades nothing.
* The forced first decision follows the same weekday rule.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EEM"
EXIT_WEEKDAY = 3  # Thursday (Monday = 0)
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["EEM"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if pd.Timestamp(ctx.date).day_of_week == EXIT_WEEKDAY:
            return {TICKER: 0.0}
        return {TICKER: LONG_WEIGHT}
