"""Short-memory trend extrapolation proxy for LLM forecasts (QQQ).

Paper: Liu, Y. (2026), "Do Large Language Models Chase Trends? Evidence from
Look-Ahead-Free Daily Forecasts of the Nasdaq-100", arXiv:2612.04972.

Rules (meta.json "rules"):
1. Decide each day at the close (rebalance D); the engine fills at the next
   session's close.
2. Compute daily simple returns of QQQ's adjusted close.
3. Compute the signal as the exponentially weighted sum of the last 10 daily
   returns with weight lambda^(k-1) on the return k sessions back, where
   lambda = 0.5^(1/1.8) (about 0.68, half-life 1.8 sessions). This is the
   paper's median half-life.
4. If the signal is above 0, set the QQQ weight to +1.0. If it is below 0, set
   the weight to -1.0. If it is exactly 0, keep the previous weight.
5. No other positions; the position is always fully long or fully short, so
   gross exposure is 1.

Implementation notes
* The most recent return (k = 1) has weight 1, the one before it lambda, and
  so on back to lambda^9 for the return 10 sessions back. 10 returns need 11
  closes; lookback = 20 always provides them.
* "Set the weight to +/-1.0" is read as a daily target: every decision returns
  the target weight, so drift between sessions is rebalanced back to exactly
  +/-1.0 (gross exposure 1).
* "Keep the previous weight" (signal exactly 0, or a non-finite signal) is
  implemented by returning None (no trade). Before the first non-zero signal
  this leaves the portfolio flat.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
N_RETURNS = 10
HALF_LIFE = 1.8
LAMBDA = 0.5 ** (1.0 / HALF_LIFE)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        returns = prices[TICKER].pct_change().iloc[1:].to_numpy(dtype=float)
        if len(returns) < N_RETURNS:
            return None
        recent = returns[-N_RETURNS:][::-1]  # recent[0] = latest return (k = 1)
        decay = LAMBDA ** np.arange(N_RETURNS, dtype=float)
        signal = float(np.dot(decay, recent))
        if not math.isfinite(signal) or signal == 0.0:
            return None
        return {TICKER: 1.0 if signal > 0.0 else -1.0}
