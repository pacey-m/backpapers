"""One-line long/short momentum rule on Indian equities.

Paper: Anirudh, K. S. (2026), "How Much of a Backtested Strategy's Profit Is
Signal? A Robustness Battery on a One-Line Momentum Rule", SSRN Working Paper.
doi:10.2139/ssrn.7719778

Rules (meta.json "rules"):
1. Universe: one instrument, INDA.
2. On each session's close, compute INDA's 20-session return as the close today
   divided by the close 20 sessions earlier, minus 1.
3. If that return is above 0, the target weight is +1.0 (100% of NAV long INDA).
   If it is below 0, the target weight is -1.0 (100% of NAV short INDA). If it
   is exactly 0, keep the current weight.
4. Return a new target only when the sign of the signal changes from the current
   position; otherwise return no change. The position is always fully invested,
   long or short, and nothing is held in cash.
5. Before 21 sessions of history are available, hold no position.

Implementation notes
* The current side is read from the sign of ctx.holdings["INDA"] (0 = flat).
  A trade is sent only when the signal's sign differs from that side, so the
  first decision with enough history opens a position, and later decisions
  return None (no change) until the sign flips.
* Between flips the position drifts with INDA's price and is not re-levered
  back to exactly +/-100%, because rule 4 says to return no change.
* A return of exactly 0 (or a non-finite value) keeps the current position,
  or stays flat if there is none.
* lookback = 30 sessions; 21 closes are needed for the 20-session return.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
MOM_SESSIONS = 20
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        current = float(ctx.holdings.get(TICKER, 0.0))
        side = (current > 0.0) - (current < 0.0)

        if len(close) < MOM_SESSIONS + 1:
            return {TICKER: 0.0} if side != 0 else None

        past = float(close.iloc[-MOM_SESSIONS - 1])
        now = float(close.iloc[-1])
        if past <= 0.0 or not math.isfinite(past) or not math.isfinite(now):
            return None
        ret = now / past - 1.0

        if ret > 0.0 and side != 1:
            return {TICKER: WEIGHT}
        if ret < 0.0 and side != -1:
            return {TICKER: -WEIGHT}
        return None
