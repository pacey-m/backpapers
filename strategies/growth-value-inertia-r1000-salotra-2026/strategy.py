"""Monthly growth-value inertia rotation (Russell 1000 ETFs).

Paper: Salotra, G. and Pinsky, E. (2026), "Inertia or Reversal? Cost-Aware
Optimization of Growth-Value Rotation with Exchange-Traded Funds", Risks.
doi:10.3390/risks14110262

Rules (meta.json "rules"):
1. On the last session of each month, compute the total return of IWF and of
   IWD over the month just completed: the month-end adjusted close divided by
   the previous month-end adjusted close, minus 1.
2. If IWF's return is greater than IWD's, set a target weight of 100% IWF and
   0% IWD.
3. Otherwise, set a target weight of 100% IWD and 0% IWF.
4. Hold the position until the next month-end decision. Trading happens only
   when the winning style changes. The portfolio is always fully invested,
   with no cash and no leverage.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  The decision date's close is the latest row, so it is the "month-end close";
  the previous month-end close is the last close of the prior calendar month.
  (The engine's forced first decision is not a month-end; there the latest
  close stands in for the month-end close.)
* Ties: rule 3 says "otherwise", so equal returns go to IWD. The extraction
  notes suggested keeping the current holding on ties; the rules take
  precedence.
* If the winner is already the only holding, return None (no trade), so trading
  happens only when the winning style changes.
* lookback = 60 sessions always contains the previous month-end. As a guard,
  if fewer than two month-ends are available, hold 50% IWF / 50% IWD (from the
  extraction notes); this should not occur in practice.
* Execution is at the next session's close (engine), not the next open.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

GROWTH = "IWF"
VALUE = "IWD"


class Strategy(BaseStrategy):
    universe = [GROWTH, VALUE]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < 2:
            return {GROWTH: 0.5, VALUE: 0.5}

        ret = month_end.iloc[-1] / month_end.iloc[-2] - 1.0
        winner, loser = (GROWTH, VALUE) if ret[GROWTH] > ret[VALUE] else (VALUE, GROWTH)

        held = {t for t, w in ctx.holdings.items() if w != 0.0}
        if held == {winner}:
            return None
        return {winner: 1.0, loser: 0.0}
