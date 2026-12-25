"""Large-to-small weekly lead-lag spread.

Paper: Lo, A. W. and MacKinlay, A. C. (1990), "When are Contrarian Profits Due to
Stock Market Overreaction?", Review of Financial Studies 3(2), 175-205.
doi:10.3386/w2977

Rules (meta.json "rules"):
1. Decide on the last NYSE session of each week.
2. Compute SPY's weekly return: the adjusted close on the decision date divided
   by the adjusted close on the last session of the previous calendar week,
   minus 1.
3. If SPY's weekly return is positive, set IWM to +100% of NAV and SPY to -100%
   of NAV (long small caps, short large caps).
4. If SPY's weekly return is negative, set IWM to -100% of NAV and SPY to +100%
   of NAV (short small caps, long large caps).
5. If SPY's weekly return is exactly zero, or there is no previous week's close
   available, hold no position (both weights 0).
6. Hold the positions until the next weekly decision, when they are reset to the
   target weights above. Gross exposure is 200% of NAV and net dollar exposure
   is zero. Uninvested capital earns nothing.

Implementation notes
* A calendar week runs Monday to Sunday (the same grouping as the ISO week).
  Each week's close is its last available close, so holiday-shortened weeks
  count as normal weeks. The current week ends on the decision date.
* Target weights are returned at every decision, so drifted positions are reset.
* The engine's one forced initial decision may fall before the end of a week;
  the same calculation is applied, using the latest close as the current one.
* lookback = 15 sessions always reaches the previous week's last session.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
SMALL = "IWM"
LARGE = "SPY"
LEG = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM"]
    rebalance = "W"
    lookback = 15

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {SMALL: 0.0, LARGE: 0.0}
        weekly = prices[SIGNAL].groupby(prices.index.to_period("W")).last()
        if len(weekly) < 2:
            return flat

        weekly_return = float(weekly.iloc[-1] / weekly.iloc[-2] - 1.0)
        if not math.isfinite(weekly_return) or weekly_return == 0.0:
            return flat

        direction = LEG if weekly_return > 0.0 else -LEG
        return {SMALL: direction, LARGE: -direction}
