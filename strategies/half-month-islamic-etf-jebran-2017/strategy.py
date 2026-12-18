"""Half-of-the-month effect in an Islamic equity ETF.

Paper: Jebran, K. and Chen, S. (2017), "Examining anomalies in Islamic equity
market of Pakistan", Journal of Sustainable Finance & Investment.
doi:10.1080/20430795.2017.1289455

Rules (meta.json "rules"):
1. Decide each session using the calendar day of that session's date.
2. If the day of month is 15 or earlier, the target weight in SPUS is 1.0 (long).
3. If the day of month is 16 or later, the target weight is 0 (cash).
4. A decision made on the close of a session is executed at the next session's
   close, per the engine.
5. Expect to be out of the market about half the time. No shorting, no leverage.

Implementation notes
* The day of month is read from ctx.date, the decision session. If the 15th
  falls on a weekend or holiday, the last session on or before the 15th is the
  last long decision.
* The strategy trades only when the target changes. It returns None, so nothing
  is traded and the position drifts with its price, whenever the current
  holding (ctx.holdings) already matches the target. This means the long
  position is not rebalanced back to exactly 1.0 each day.
* The price data is not needed for the signal. lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPUS"
LAST_LONG_DAY = 15
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        want_long = int(ctx.date.day) <= LAST_LONG_DAY
        held = float(ctx.holdings.get(TICKER, 0.0)) > 0.0
        if want_long == held:
            return None
        return {TICKER: LONG_WEIGHT if want_long else 0.0}
