"""10/75-day moving average crossover on the Nifty 50.

Paper: Yadav, A. and Shewale, B. (2026), "Do Simple Trading Rules Survive Out of
Sample? Evidence On Backtest Overfitting and Trading Costs from Indian Equity
Indices, With Lessons for No-Code Backtesting Platforms", Iconic Research and
Engineering Journals 10(5). doi:10.64388/ire1725814

Rules (meta.json "rules"):
1. Each day, take the daily closes of the Nifty 50 index (^NSEI) up to and
   including the decision date. Compute the simple average of the last 10 closes
   (fast) and of the last 75 closes (slow), both including the latest close.
2. If the fast average is strictly above the slow average, hold 100% of NAV in
   INDY. Otherwise hold 0% and keep everything in cash. There is no short
   position and no leverage. The rule is expected to be out of the market
   roughly a third of the time.
3. Evaluate the signal at every daily close and apply the resulting position
   from the following session. There is no other filter, stop or volatility
   scaling.

Implementation notes
* The averages use the non-missing ^NSEI closes only: NaN rows are dropped
  before taking the last 10 and 75 values.
* ^NSEI is a signal only and is never given a weight.
* With fewer than 75 index closes, the strategy holds cash.
* Equal averages mean cash.
* A trade is sent only when the position has to change. When INDY is already
  held (or already flat) as the signal requires, the result is None.
* The engine executes an order at the close of the session after the decision,
  which implements rule 3.
* lookback = 100 NYSE sessions leaves room for missing index closes while still
  covering the 75 needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "INDY"
SIGNAL = "^NSEI"
FAST = 10
SLOW = 75


class Strategy(BaseStrategy):
    universe = ["INDY", "^NSEI"]
    rebalance = "D"
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        index_closes = prices[SIGNAL].dropna()
        want_long = False
        if len(index_closes) >= SLOW:
            fast = float(index_closes.iloc[-FAST:].mean())
            slow = float(index_closes.iloc[-SLOW:].mean())
            want_long = fast > slow

        is_long = ctx.holdings.get(TRADED, 0.0) > 0.0
        if want_long == is_long:
            return None
        return {TRADED: 1.0 if want_long else 0.0}
