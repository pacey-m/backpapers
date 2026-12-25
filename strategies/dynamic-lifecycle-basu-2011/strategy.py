"""Performance-target switching between stocks and bonds.

Paper: Basu, A. K., Byrne, A. and Drew, M. E. (2011), "Dynamic Lifecycle
Strategies for Target Date Retirement Funds", The Journal of Portfolio
Management 37(2). doi:10.3905/jpm.2011.37.2.083

Rules (meta.json "rules"):
1. Decide at each month-end close.
2. Take SPY's adjusted close on the decision date and its adjusted close 504
   sessions earlier (about two years).
3. Compute the annualised compound return over that window: (close on the
   decision date / close 504 sessions earlier) to the power 252/504, minus 1.
4. The target is 10% a year. If the annualised return is greater than or equal
   to 10%, the target is met: hold 50% IEF and 50% SHY, and 0% SPY.
5. Otherwise the portfolio is behind target: hold 100% SPY, and 0% IEF and SHY.
6. If fewer than 505 closes of SPY are available, hold no position.
7. The rule is long-only and unlevered. It is expected to be out of stocks a
   substantial part of the time (our estimate is a third or more).

Implementation notes
* The window is counted in daily sessions, not month-ends: the last row of
  ``prices`` against the row 504 sessions before it (505 closes in all).
* The signal uses SPY only and does not depend on current holdings. The full
  target weights of all three tickers are returned at every decision.
* The engine's one forced initial decision, before the backtest starts, need not
  be a month-end; the same rule is applied to the closes up to that date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 504
SESSIONS_PER_YEAR = 252
TARGET_RETURN = 0.10
CONSERVATIVE_SLICE = 0.50


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "SHY"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        spy = prices["SPY"].dropna()
        if len(spy) < WINDOW + 1:
            return {"SPY": 0.0, "IEF": 0.0, "SHY": 0.0}

        ratio = float(spy.iloc[-1]) / float(spy.iloc[-(WINDOW + 1)])
        annualised = ratio ** (SESSIONS_PER_YEAR / WINDOW) - 1.0

        if annualised >= TARGET_RETURN:
            return {"SPY": 0.0, "IEF": CONSERVATIVE_SLICE, "SHY": CONSERVATIVE_SLICE}
        return {"SPY": 1.0, "IEF": 0.0, "SHY": 0.0}
