"""Bond timing with the term spread and depressed small-cap prices.

Paper: Keim, D. B. and Stambaugh, R. F. (1986), "Predicting returns in the stock
and bond markets", Journal of Financial Economics.
doi:10.1016/0304-405x(86)90070-x

Rules (meta.json "rules"):
1. Decide on the last NYSE session of each month, using daily closes up to and
   including that session. Forward-fill any missing values of ^TNX, ^IRX and
   ^RUT.
2. Term spread: for each session compute the ^TNX close minus the ^IRX close
   (both in percentage points). The term-spread signal is on (1) if today's
   spread is strictly above the simple average of the daily spread over the last
   504 sessions, including today; otherwise it is off (0).
3. Small-cap price level: the small-cap signal is on (1) if today's ^RUT close is
   strictly below the simple average of the daily ^RUT closes over the last 504
   sessions, including today; otherwise it is off (0).
4. Score = term-spread signal + small-cap signal, so it is 0, 1 or 2.
5. Set the weight of TLT to 0.25 x score and the weight of HYG to 0.25 x score.
   Total invested is therefore 0%, 50% or 100% of NAV.
6. The rest of the capital stays in cash and earns nothing. ^TNX, ^IRX and ^RUT
   always have weight 0. No short positions and no leverage.
7. If fewer than 504 sessions of signal history are available, hold only cash.
8. The portfolio is expected to be fully in cash in a substantial share of months
   (those with a narrow spread and small caps above trend) and only half
   invested in many others.

Implementation notes
* Rule 8 describes the expected behaviour and adds no trading condition.
* lookback = 520 sessions: the 504-session averages plus a few extra rows, so a
  missing value at the start of the averaging window can still be forward-filled
  from an earlier close.
* Rule 7 is applied to each signal: both the spread and ^RUT need 504
  non-missing values after forward-filling, otherwise all weights are 0.
* The spread is a simple difference (^IRX can be near zero or negative).
* The engine's one forced initial decision is not a month-end; there the latest
  close is used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 504
WEIGHT_PER_SCORE = 0.25
TRADED = ["TLT", "HYG"]
SIGNALS = ["^TNX", "^IRX", "^RUT"]


class Strategy(BaseStrategy):
    universe = ["TLT", "HYG", "^TNX", "^IRX", "^RUT"]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        signals = prices[SIGNALS].ffill()
        spread = (signals["^TNX"] - signals["^IRX"]).iloc[-WINDOW:]
        small_cap = signals["^RUT"].iloc[-WINDOW:]
        if spread.count() < WINDOW or small_cap.count() < WINDOW:
            return target

        spread_on = int(spread.iloc[-1] > spread.mean())
        small_cap_on = int(small_cap.iloc[-1] < small_cap.mean())
        score = spread_on + small_cap_on

        for ticker in TRADED:
            target[ticker] = WEIGHT_PER_SCORE * score
        return target
