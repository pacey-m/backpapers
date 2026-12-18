"""Pattern-conditioned Markov probability of an upward move (SPY, daily).

Paper: Singh, Y. (2026), "State-Reward Alignment and Rich State Representations
in Financial Reinforcement Learning", SSRN working paper. doi:10.2139/ssrn.7707598
(Loose rule-based proxy of one feature type; implemented from the abstract.)

Rules (meta.json "rules"):
1. Each session, compute the sign of each daily close-to-close return (up = 1 if
   the return is above 0, otherwise 0) over the last 500 sessions of SPY.
2. Define the current pattern as the tuple of the last 3 daily signs
   (8 possible patterns).
3. Look at all earlier days within the window whose preceding 3 signs match the
   current pattern, and for each take the sign of the following day's return.
   Only use days whose following day is already known, so there is no look-ahead.
4. Let n be the number of such matches and k the number that were followed by an
   up day. Estimate P_up = (k + 1) / (n + 2) (Laplace smoothing).
5. If n < 30, hold flat (weight 0).
6. Otherwise, if P_up > 0.55, target weight +1.0 in SPY. If P_up < 0.45, target
   weight -1.0. If P_up is between 0.45 and 0.55, target weight 0.
7. Rebalance daily. Trades execute at the next session's close. The rest of the
   capital is in cash, which earns nothing.
8. Expected to be flat or short a substantial part of the time.

Implementation notes
* The window is the last 500 daily returns r[0..499], r[499] being the return
  into the decision date t. The current pattern is the signs of r[497..499].
  A candidate match is a day s (2 <= s <= 498) whose signs r[s-2..s] equal the
  pattern; its outcome is the sign of r[s+1], which is always known (s+1 <= t).
* Following the extraction notes, the strategy stays flat unless at least 504
  closes are available (lookback = 504; only the last 500 returns are used).
* A zero return counts as "down" (sign 0), as the rules state.
* The target weight is sent every session (daily rebalance), so drift is reset
  to exactly +1, -1 or 0 each day.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
WINDOW = 500
PATTERN_LEN = 3
MIN_CLOSES = 504
MIN_MATCHES = 30
UPPER = 0.55
LOWER = 0.45


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 504

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        if len(close) < MIN_CLOSES:
            return {TICKER: 0.0}

        rets = close.pct_change().iloc[-WINDOW:].to_numpy(dtype=float)
        if len(rets) < WINDOW or not np.all(np.isfinite(rets)):
            return {TICKER: 0.0}
        up = (rets > 0.0).astype(int)

        pattern = up[-PATTERN_LEN:]
        n = 0
        k = 0
        # s indexes the last day of a 3-sign pattern; outcome is up[s + 1].
        for s in range(PATTERN_LEN - 1, len(up) - 1):
            if np.array_equal(up[s - PATTERN_LEN + 1 : s + 1], pattern):
                n += 1
                k += int(up[s + 1])

        if n < MIN_MATCHES:
            return {TICKER: 0.0}

        p_up = (k + 1) / (n + 2)
        if p_up > UPPER:
            return {TICKER: 1.0}
        if p_up < LOWER:
            return {TICKER: -1.0}
        return {TICKER: 0.0}
