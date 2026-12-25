"""VIX-change timing between leveraged bull and bear ETFs.

Paper: Holzhauer, H. M., Lu, X., McLeod, R. W. and Mehran, J. (2013),
"Bad news bears: Effects of expected market volatility on daily tracking
error of leveraged bull and bear ETFs", Managerial Finance.
doi:10.1108/mf-09-2012-0203

The paper gives no trading rule. The rule below is the library's own
construction (see meta.replication.deviations).

Rules (meta.json "rules"):
1. Decide on every session's close (daily rebalance).
2. Compute the one-day percentage change of the ^VIX close:
   chg = VIX_t / VIX_{t-1} - 1.
3. If chg < 0 (VIX fell): target weights SSO = +1.0, SDS = 0.
4. If chg >= 0 (VIX rose or was unchanged): target weights SDS = +1.0, SSO = 0.
5. ^VIX always has weight 0. Trades fill at the next session's close, as the
   engine does.
6. The strategy is always invested in one of the two ETFs; there is no cash
   position except on the first day, before the VIX history is available.

Implementation notes
* "Daily rebalance" is read literally: the target weights are returned on
  every session. On days when the signal does not flip, this resets the held
  ETF to exactly 100% of NAV, which only trades the small drift.
* If the VIX change cannot be computed (fewer than two rows, a NaN close or a
  non-positive previous close), the strategy holds no position (all cash).
* ^VIX is a signal only and always gets weight 0.
* Expect very high turnover and heavy trading costs.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^VIX"
BULL = "SSO"
BEAR = "SDS"
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["^VIX", "SSO", "SDS"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {SIGNAL: 0.0, BULL: 0.0, BEAR: 0.0}
        vix = prices[SIGNAL]
        if len(vix) < 2:
            return flat
        today = float(vix.iloc[-1])
        prev = float(vix.iloc[-2])
        if not (math.isfinite(today) and math.isfinite(prev)) or prev <= 0.0:
            return flat
        chg = today / prev - 1.0
        if chg < 0.0:
            return {SIGNAL: 0.0, BULL: WEIGHT, BEAR: 0.0}
        return {SIGNAL: 0.0, BULL: 0.0, BEAR: WEIGHT}
