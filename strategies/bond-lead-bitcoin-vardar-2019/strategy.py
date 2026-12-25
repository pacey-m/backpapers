"""Bond-to-Bitcoin return spillover.

Paper: Vardar, G. and Aydoğan, B. (2019), "Return and volatility spillovers
between Bitcoin and other asset classes in Turkey: Evidence from VAR-BEKK-GARCH
approach", EuroMed Journal of Business. doi:10.1108/emjb-10-2018-0066

Rules (meta.json "rules"):
1. Decide on the last NYSE session of each week.
2. Compute the signal as EMLC's adjusted close on that session divided by its
   adjusted close on the last session of the previous week, minus 1.
3. If the signal is positive, set the GBTC weight to +1.0 (long 100% of NAV).
4. If the signal is negative, set the GBTC weight to -1.0 (short 100% of NAV).
5. If the signal is exactly zero, or either close is missing, leave the position
   unchanged.
6. EMLC always has weight 0. Any capital not in GBTC stays in cash.

Implementation notes
* Weeks are calendar (Monday to Sunday, i.e. ISO) weeks of the price index. The
  comparison close is the last row before the decision date's week; the current
  close is the last row. A missing value in either row is not filled from an
  earlier session.
* "Leave the position unchanged" returns None, so nothing is traded. If nothing
  is held yet (for example at the first decision), nothing is held.
* A non-zero signal re-sets GBTC to the full +1.0 or -1.0 every week, even when
  the sign has not changed.
* The engine's forced first decision may not be the last session of a week; the
  latest close then stands in for the week's close.
* lookback = 15 sessions always reaches the previous week's last session.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "GBTC"
SIGNAL = "EMLC"
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["GBTC", "EMLC"]
    rebalance = "W"
    lookback = 15

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        bond = prices[SIGNAL]
        weeks = prices.index.to_period("W")
        earlier = bond[weeks < weeks[-1]]
        if earlier.empty:
            return None

        latest = float(bond.iloc[-1])
        previous = float(earlier.iloc[-1])
        if not (math.isfinite(latest) and math.isfinite(previous)) or previous <= 0.0:
            return None

        signal = latest / previous - 1.0
        if signal > 0.0:
            return {TRADED: POSITION, SIGNAL: 0.0}
        if signal < 0.0:
            return {TRADED: -POSITION, SIGNAL: 0.0}
        return None
