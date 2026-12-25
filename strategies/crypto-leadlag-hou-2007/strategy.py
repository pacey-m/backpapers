"""Crypto lead-lag: small coins follow Bitcoin and Ether.

Paper: Hou, K. (2007), "Industry Information Diffusion and the Lead-lag Effect
in Stock Returns", Review of Financial Studies 20(4), 1113-1138.
doi:10.1093/revfin/hhm003. Applying its big-to-small lead-lag idea to crypto is
our own extension, not something the paper tested.

Rules (meta.json "rules"):
1. Use daily crypto closes (every calendar day is a session) and decide on the
   last session of each week.
2. Compute the past-week return of BTC-USD and of ETH-USD as the latest close
   divided by the close 7 sessions earlier, minus 1.
3. The leader signal is the simple average of these two returns. BTC-USD and
   ETH-USD are never traded: their weights are always 0.
4. The follower basket is LTC-USD, XRP-USD, BCH-USD, ADA-USD, XLM-USD, TRX-USD,
   ETC-USD and DASH-USD. A coin is eligible if it has a valid close on the
   decision date.
5. If the signal is positive, hold every eligible follower coin long in equal
   weights that sum to +100% of NAV (12.5% each when all eight are eligible).
6. If the signal is negative, hold every eligible follower coin short in equal
   weights that sum to -100% of NAV (-12.5% each when all eight are eligible).
7. If the signal is exactly zero, or either leader's return cannot be computed,
   hold nothing.
8. Weights are reset to these targets at every weekly decision and held until
   the next one. The position is always fully long or fully short apart from the
   zero or missing-data case.

Implementation notes
* A "valid close" is a finite, positive price in the decision date's row.
  Missing closes are not forward-filled.
* A leader's return needs a valid close both on the decision date and 7 rows
  earlier, so lookback = 8.
* If no follower is eligible, every weight is 0.
* Fresh target weights are returned on every call, even if the sign of the
  signal is unchanged. The engine's one forced initial decision need not be a
  week-end; the same rules apply there to the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LEADERS = ["BTC-USD", "ETH-USD"]
FOLLOWERS = [
    "LTC-USD",
    "XRP-USD",
    "BCH-USD",
    "ADA-USD",
    "XLM-USD",
    "TRX-USD",
    "ETC-USD",
    "DASH-USD",
]
RETURN_SESSIONS = 7
BASKET_GROSS = 1.0


def _is_valid(price: float) -> bool:
    return math.isfinite(price) and price > 0.0


class Strategy(BaseStrategy):
    universe = LEADERS + FOLLOWERS
    rebalance = "W"
    lookback = RETURN_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        if len(prices) <= RETURN_SESSIONS:
            return target

        returns = []
        for leader in LEADERS:
            latest = float(prices[leader].iloc[-1])
            earlier = float(prices[leader].iloc[-1 - RETURN_SESSIONS])
            if not (_is_valid(latest) and _is_valid(earlier)):
                return target
            returns.append(latest / earlier - 1.0)

        signal = sum(returns) / len(returns)
        if signal == 0.0:
            return target

        eligible = [t for t in FOLLOWERS if _is_valid(float(prices[t].iloc[-1]))]
        if not eligible:
            return target

        weight = math.copysign(BASKET_GROSS / len(eligible), signal)
        for ticker in eligible:
            target[ticker] = weight
        return target
