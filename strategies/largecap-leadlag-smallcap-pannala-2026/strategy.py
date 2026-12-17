"""Large-cap to small-cap next-day lead-lag.

Paper: Pannala, H. (2026), "When Are Stock Markets Predictable? Evidence Across
Time, Firm Size, and Market Development", American Journal for Young
Scientists. doi:10.67194/ajfys.v3i1.001

Rules (meta.json "rules"):
1. Each session close t, compute SPY's daily simple return
   r_L(t) = close_t / close_{t-1} - 1.
2. If r_L(t) > 0, set the target weight of IWM to +1.0. If r_L(t) < 0, set it
   to -1.0. If r_L(t) == 0, keep the previous weight.
3. The SPY weight is always 0. It is a signal only.
4. Rebalance daily. Orders fill at the next session's close under the engine's
   standard timing, and the engine charges the 5 bps cost per unit traded.
5. The position is always fully invested, long or short IWM, so it is out of
   the market 0% of the time.

Implementation notes
* rebalance = "D". On a nonzero SPY return the IWM target (+1.0 or -1.0) is
  sent every session, so the position is reset to exactly +/-100% of NAV each
  day. This is the literal reading of "set the target weight" plus "rebalance
  daily".
* On a zero SPY return, IWM is returned as None, so the current position is
  kept untouched (not traded, drifting with its price). If nothing is held yet,
  as on the first decision, the position stays at 0 until a nonzero SPY return
  appears.
* A missing (NaN) SPY return is treated like a zero return: the previous weight
  is kept.
* SPY is always given weight 0.0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
TRADED = "IWM"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        spy = prices[SIGNAL]
        r_l = float("nan")
        if len(spy) >= 2:
            prev, last = float(spy.iloc[-2]), float(spy.iloc[-1])
            if math.isfinite(prev) and math.isfinite(last) and prev != 0.0:
                r_l = last / prev - 1.0

        if math.isfinite(r_l) and r_l > 0.0:
            return {SIGNAL: 0.0, TRADED: LONG_WEIGHT}
        if math.isfinite(r_l) and r_l < 0.0:
            return {SIGNAL: 0.0, TRADED: SHORT_WEIGHT}
        # r_L(t) == 0 (or unavailable): keep the previous IWM weight.
        return {SIGNAL: 0.0, TRADED: None}
