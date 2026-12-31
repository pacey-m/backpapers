"""Month-end rebalancing flow front-running with reversal (SPY vs TLT).

Paper: Mthembu, S. (2026), "Six Remixed Anomalies, One Frozen Test:
Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the
Month Does Not", Zenodo. doi:10.5281/zenodo.24629009

Rules (meta.json "rules"):
1. Trade only SPY and TLT, checking once a day. Count NYSE sessions within each
   calendar month and call the last session of the month L, the one before it
   L-1 and the one before that L-2.
2. Signal for each month-end: take each ETF's month-to-date return from the
   previous month's last adjusted close to the close of session L-2. The gap is
   the SPY return minus the TLT return. The month triggers only if the absolute
   gap is greater than 0.02.
3. Front-running leg (k = 1): at the L-2 decision, if the month triggers, target
   the pair against the leader, filled at the close of L-1 and held over session
   L. If the gap is positive, SPY is -1.0 and TLT is +1.0; if negative, SPY is
   +1.0 and TLT is -1.0 (100% of NAV per leg is our choice). If the month does
   not trigger, target zero in both.
4. Reversal leg (2 sessions): at the L-1 decision, if the month triggered, target
   the exact opposite of the front-running position (same signal from L-2),
   filled at the close of L and held over the first two sessions of the new month.
5. Exit and all other days: make no change at the L decision. At the decision on
   the first session of the new month, target zero in both ETFs, filled at the
   close of the second session. On every other day the portfolio stays flat,
   including all of a month-end that did not trigger.

Implementation notes
* L, L-1 and L-2 are read from ctx.sessions_left_in_month (0, 1 and 2), which
  the engine takes from the published NYSE schedule.
* The signal base is the last close dated in an earlier calendar month. At the
  L-1 decision the gap is recomputed from the second-to-last row (L-2), so the
  L-1 close does not enter the signal.
* "Stays flat" is implemented as explicit zero targets, which trade nothing when
  no position is held.
* lookback = 30 sessions always reaches the previous month's last close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

THRESHOLD = 0.02
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        flat = {"SPY": 0.0, "TLT": 0.0}
        left = ctx.sessions_left_in_month

        if left == 0:  # L: keep the position
            return None
        if left not in (1, 2):  # includes the exit on the first session of a month
            return flat

        earlier = prices[prices.index.to_period("M") < ctx.date.to_period("M")]
        if earlier.empty:
            return flat
        base = earlier.iloc[-1]
        # The L-2 close: today's row at L-2, the previous row at L-1.
        signal_close = prices.iloc[-1] if left == 2 else prices.iloc[-2]

        month_to_date = signal_close / base - 1.0
        gap = float(month_to_date["SPY"] - month_to_date["TLT"])
        if not abs(gap) > THRESHOLD:
            return flat

        # Front-running leg: short the leader, buy the laggard.
        spy = -LEG_WEIGHT if gap > 0.0 else LEG_WEIGHT
        if left == 1:  # reversal leg: the exact opposite
            spy = -spy
        return {"SPY": spy, "TLT": -spy}
