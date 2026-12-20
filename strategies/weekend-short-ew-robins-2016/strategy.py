"""Short the weekend on the equal-weight market.

Paper: Robins, R. P. and Smith, G. P. (2016), "No More Weekend Effect",
Critical Finance Review. doi:10.1561/104.00000038

Rules (meta.json "rules"):
1. Instrument: RSP only. Decisions are made daily at the close, and orders
   fill at the next session's close.
2. On every Thursday session (the session before Friday), set the target
   weight of RSP to -1.0. It fills at Friday's close, so the short is held
   over the weekend.
3. On every Friday session, set the target weight to 0 (flat). It fills at
   Monday's close, which captures the Friday-close to Monday-close return.
4. On Monday to Wednesday sessions, keep weight 0.
5. If Friday is a market holiday, treat the last session of the week as the
   Friday: shorting on the second-to-last session and flattening on the last.
   If this is hard to detect, the plain Thursday/Friday weekday rule is
   acceptable.
6. The strategy is out of the market (flat) at the close of Monday through
   Thursday. It is short only over the weekend.

Implementation notes
* The weekday comes from ctx.date. The target is -1.0 on a Thursday session
  and 0 on every other session.
* Holidays (rule 5): the contract tells us whether today is the last session
  of the week (ctx.is_week_end), but not whether tomorrow will be. So we use
  the plain weekday rule that rule 5 permits, with one guard. A Thursday that
  is itself the last session of its week, because Friday is a holiday such as
  Good Friday, is not shorted. Its order would fill on the following Monday,
  which would leave the strategy short from Monday to Monday instead of over
  the weekend. Weeks without a Thursday session (or whose Friday is a
  holiday) therefore have no trade.
* When flat and the target is 0, return None (nothing to trade). Otherwise
  return the target weight, so any stray position is closed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "RSP"
SHORT_WEIGHT = -1.0
THURSDAY = 3  # pandas day_of_week: Monday = 0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        is_thursday = ctx.date.day_of_week == THURSDAY
        target = SHORT_WEIGHT if (is_thursday and not ctx.is_week_end) else 0.0
        held = float(ctx.holdings.get(TICKER, 0.0))
        if target == 0.0 and held == 0.0:
            return None
        return {TICKER: float(target)}
