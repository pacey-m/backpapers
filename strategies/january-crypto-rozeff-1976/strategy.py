"""January effect in crypto.

Paper: Rozeff, M. S. and Kinney, W. R. (1976), "Capital market seasonality: The
case of stock returns", Journal of Financial Economics 3(4), 379-402.
doi:10.1016/0304-405x(76)90028-3
(The paper studies US stocks; applying its January pattern to crypto is an
extension.)

Rules (meta.json "rules"):
1. The universe is BTC-USD, ETH-USD and LTC-USD on the 24/7 crypto calendar;
   the rule is evaluated every day.
2. On each decision date t, look only at the calendar: the position is wanted if
   the date two calendar days after t falls in January. Trades execute at the
   next day's close, so this holds the basket from the close of 31 December to
   the close of 31 January.
3. Entry: if the position is wanted and nothing is held (normally on
   30 December), set a long weight of one third of NAV in each of the three coins
   (total 100%, no leverage).
4. While the position is wanted and already held, make no change: the weights
   drift with prices and are not rebalanced during January.
5. Exit: if the position is not wanted (from the decision on 30 January until the
   decision on 30 December), set all three weights to zero and keep the capital
   in cash, which earns nothing.
6. The strategy is expected to be out of the market about eleven months of every
   twelve (roughly 92% of the time).

Implementation notes
* "Nothing held" means ctx.holdings is empty. If the first decision of a
  backtest already falls inside the window, the basket is entered then.
* Outside the window, zero weights are sent only while something is held;
  when already flat the strategy returns None (no change).
* The engine only passes priced rows for every coin, so each coin always gets
  its one third.
* The signal uses the calendar only, so lookback is a single row.
* Rule 6 is a description of the result, not a separate condition.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

DAYS_AHEAD = 2
HOLD_MONTH = 1


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        wanted = (ctx.date + pd.Timedelta(days=DAYS_AHEAD)).month == HOLD_MONTH
        held = bool(ctx.holdings)

        if wanted and not held:
            weight = 1.0 / len(self.universe)
            return {t: weight for t in self.universe}
        if not wanted and held:
            return {t: 0.0 for t in self.universe}
        return None
