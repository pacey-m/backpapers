"""Day-of-week effect: long Friday, short Monday in developed-market ETFs.

Paper: Cinko, M., Avci, E., Aybars, A. and Oner, M. (2015), "Analyzing the
Existence of the Day of the Week Effect in Selected Developed Country Stock
Exchanges", International Journal of Economics and Finance 7(5), 96-.
doi:10.5539/ijef.v7n5p96

Rules (meta.json "rules"):
1. Universe: the 10 ETFs listed, equal weight, so each position is +/-10% of
   NAV and gross exposure is at most 100%.
2. The engine fills each decision at the next session's close. A position that
   earns a given day's close-to-close return must therefore be decided two
   sessions earlier (the day before the previous close).
3. On a Wednesday session (or the last session before Thursday if Thursday is
   a holiday), set target weights to +10% in each ETF. The position is built
   at Thursday's close and earns Friday's return.
4. On a Thursday session, set target weights to -10% in each ETF. The long is
   closed and the short opened at Friday's close, so the short earns Monday's
   return.
5. On a Friday session, set all weights to 0. The short is closed at Monday's
   close.
6. On Monday and Tuesday sessions, keep weights at 0.
7. Use the weekday of the decision date. If a holiday removes a session, apply
   the rule to the actual weekday of the remaining sessions, and if the Friday
   session does not exist, the latest session of that week plays the role of
   Friday.
8. Rebalance daily. The strategy is in the market about 40% of the time, long
   about 20% and short about 20%.

Implementation notes
* The role of a decision date comes from its weekday (ctx.date.day_of_week:
  Monday = 0 ... Friday = 4). The last session of the week (ctx.is_week_end)
  always takes the Friday role (weights 0), so when Friday is a holiday the
  Thursday session goes flat instead of short (rule 7).
* Rule 3's holiday clause is read literally: when Thursday is a holiday the
  last session before it is the Wednesday itself, so only Wednesday sessions
  go long. If Wednesday itself is a holiday there is no long that week (a
  Tuesday decision cannot know that Wednesday is missing).
* Weights are returned every session (rebalance "D"); identical zero targets
  cause no trades.
* An ETF without a valid latest price gets weight 0; the others keep their
  10% each (no re-scaling).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.10
WEDNESDAY = 2
THURSDAY = 3
FRIDAY = 4


class Strategy(BaseStrategy):
    universe = ["SPY", "EWJ", "EWG", "EWU", "EWQ", "EWA", "EWC", "EWL", "EWP", "EWI"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(ctx.date.day_of_week)
        if weekday == FRIDAY or ctx.is_week_end:
            side = 0.0
        elif weekday == WEDNESDAY:
            side = WEIGHT
        elif weekday == THURSDAY:
            side = -WEIGHT
        else:
            side = 0.0

        last = prices.iloc[-1]
        out: dict[str, float] = {}
        for t in self.universe:
            price = float(last[t]) if t in last.index else float("nan")
            valid = math.isfinite(price) and price > 0.0
            out[t] = float(side) if valid else 0.0
        return out
