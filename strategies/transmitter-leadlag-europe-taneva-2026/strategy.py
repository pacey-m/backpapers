"""European transmitter lead-lag (DAX/CAC to other European markets).

Paper: Taneva-Angelova, G. and Ivanov, A. (2026), "Financial Connectedness in
European Equity Markets: ECB Monetary Policy Surprises and Predictive
Evidence", Journal of Risk and Financial Management. doi:10.3390/jrfm19121021

Rules (meta.json "rules"):
1. Transmitters are EWG and EWQ. Followers are EWU, EWP, EWI, EWN, EWL and EWD.
2. Decide on the last session of each week. Compute each transmitter's
   5-session close-to-close return, then average the two.
3. If the average transmitter return is above 0, hold each of the 6 followers
   long at weight +1/6. If it is below 0, hold each follower short at weight
   -1/6. If it is exactly 0, hold no positions.
4. Transmitters are never traded (weight 0). Gross exposure is 1 and unused
   capital stays in cash earning nothing.
5. Trades execute at the next session's close.

Implementation notes
* rebalance = "W": the engine calls weights on the last session of each week
  (plus one forced initial decision before reporting starts, which may fall
  mid-week; it uses the same rule).
* The 5-session return is close[t] / close[t-5] - 1, which needs 6 rows. With
  fewer than 6 rows, or a missing/non-positive price, the decision is skipped
  (return None, keep current positions), as the extraction notes say.
* Every weekly decision re-sends the target weights, so the followers are
  rebalanced back to exactly +/-1/6 each week (the rules give fixed weights).
* Execution at the next session's close is handled by the engine.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TRANSMITTERS = ["EWG", "EWQ"]
FOLLOWERS = ["EWU", "EWP", "EWI", "EWN", "EWL", "EWD"]
RET_SESSIONS = 5
FOLLOWER_WEIGHT = 1.0 / len(FOLLOWERS)


class Strategy(BaseStrategy):
    universe = ["EWG", "EWQ", "EWU", "EWP", "EWI", "EWN", "EWL", "EWD"]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < RET_SESSIONS + 1:
            return None
        rets = []
        for t in TRANSMITTERS:
            now = float(prices[t].iloc[-1])
            then = float(prices[t].iloc[-1 - RET_SESSIONS])
            if not (math.isfinite(now) and math.isfinite(then)) or then <= 0.0:
                return None
            rets.append(now / then - 1.0)
        avg = sum(rets) / len(rets)

        if avg > 0.0:
            w = FOLLOWER_WEIGHT
        elif avg < 0.0:
            w = -FOLLOWER_WEIGHT
        else:
            w = 0.0

        out = {t: 0.0 for t in TRANSMITTERS}
        out.update({f: w for f in FOLLOWERS})
        return out
