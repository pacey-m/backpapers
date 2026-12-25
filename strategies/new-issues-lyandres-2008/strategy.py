"""New issues puzzle: short recent IPOs, long small-cap growth.

Paper: Lyandres, E., Sun, L. and Zhang, L. (2008), "The New Issues Puzzle:
Testing the Investment-Based Explanation", Review of Financial Studies.
doi:10.1093/rfs/hhm058

Rules (meta.json "rules"):
1. At the last session of each month, set the target weight of IPO (the
   recent-IPO ETF) to -50% of NAV (short).
2. At the same time, set the target weight of IWO (small-cap growth ETF) to
   +50% of NAV (long).
3. The position is always on: there is no timing signal, and the two legs are
   reset to equal dollar size every month.
4. The rest of the capital stays in uninvested cash. If either ETF has no price
   on the decision date or earlier, hold nothing.

Implementation notes
* The target weights are returned at every decision, so drift is reset monthly.
  This includes the engine's one forced initial decision before the reporting
  start, which is not a month-end.
* "No price on the decision date or earlier" is read as: the ETF has no valid
  close anywhere in the window ending on the decision date. Both weights are
  then zero.
* No signal needs history, so the lookback is only a few sessions.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "IWO"
SHORT_TICKER = "IPO"
LEG_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = ["IWO", "IPO"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        priced = all(bool(prices[t].notna().any()) for t in self.universe)
        if not priced:
            return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
        return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
